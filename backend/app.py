import os
import io
import requests
import google.generativeai as genai
from flask import Flask, request, jsonify, session, send_from_directory
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.utils import secure_filename
from dotenv import load_dotenv, find_dotenv
import time

# --- GOOGLE CLOUD IMPORTS ---
from google.cloud import speech
from google.cloud import translate  # Updated import for Translate v3
from google.oauth2 import service_account

# Load environment variables from .env file
load_dotenv(find_dotenv())

# 1. DEFINE the path to your JSON key file
key_path = "credentials.json"
credentials = service_account.Credentials.from_service_account_file(key_path)

# Initialize Google Cloud clients with credentials
speech_client = speech.SpeechClient(credentials=credentials)
translate_client = translate.TranslationServiceClient(credentials=credentials)

# Define your Google Cloud Project ID and location for Translation API
project_id = os.getenv("GOOGLE_CLOUD_PROJECT_ID")
location = os.getenv("GOOGLE_CLOUD_LOCATION", "global")
parent = f"projects/{project_id}/locations/{location}"

app = Flask(__name__)
CORS(app)

# Database and Secret Key Configuration
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL') or 'sqlite:///db.sqlite'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY') or 'a_super_secret_key'

# File Upload Configuration
UPLOAD_FOLDER = 'uploads'
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Configure Google Gemini API
genai.configure(api_key=os.environ.get('GEMINI_API_KEY'))

# Initialize Database
db = SQLAlchemy(app)

# User model
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


@app.route('/signup', methods=['POST'])
def signup():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    if not username or not password:
        return jsonify({'message': 'Username and password are required.'}), 400
    if User.query.filter_by(username=username).first():
        return jsonify({'message': 'Username already exists.'}), 409
    new_user = User(username=username)
    new_user.set_password(password)
    db.session.add(new_user)
    db.session.commit()
    return jsonify({'message': 'User created successfully!'}), 201

@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    user = User.query.filter_by(username=data.get('username')).first()
    if user and user.check_password(data.get('password')):
        session['user_id'] = user.id
        return jsonify({'message': 'Login successful!', 'username': user.username}), 200
    return jsonify({'message': 'Invalid credentials'}), 401

@app.route('/logout', methods=['POST'])
def logout():
    session.pop('user_id', None)
    return jsonify({'message': 'Logout successful!'}), 200

@app.route('/translate', methods=['POST'])
def translate_audio():
    if 'audio' not in request.files:
        return jsonify({'error': 'No audio file provided'}), 400

    audio_file = request.files['audio']

    punjabi_text = ""
    try:
        # Create the audio object with the file content
        audio = speech.RecognitionAudio(content=audio_file.read())

        # Configure the recognition request for Punjabi
        config = speech.RecognitionConfig(
            encoding=speech.RecognitionConfig.AudioEncoding.WEBM_OPUS,
            sample_rate_hertz=48000,
            language_code='pa-IN',
        )

        # Transcribe the audio
        response = speech_client.recognize(config=config, audio=audio)
        for result in response.results:
            punjabi_text += result.alternatives[0].transcript

    except Exception as e:
        return jsonify({'error': f'Google STT error: {str(e)}'}), 500

    if not punjabi_text:
        return jsonify({'error': 'Could not transcribe audio. The audio might be empty or in the wrong format.'}), 400

    try:
        # Use TranslationServiceClient for v3 API
        response = translate_client.translate_text(
            request={
                "parent": parent,
                "contents": [punjabi_text],
                "mime_type": "text/plain",
                "source_language_code": "pa",
                "target_language_code": "en",
            }
        )
        english_text = response.translations[0].translated_text

    except Exception as e:
        return jsonify({'error': f'Google Translation API error: {str(e)}'}), 500

    return jsonify({
        'punjabi_text': punjabi_text,
        'english_text': english_text
    }), 200

@app.route('/upload_image', methods=['POST'])
def upload_image():
    if 'image' not in request.files:
        return jsonify({'error': 'No image file provided'}), 400
    
    file = request.files['image']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    
    if file:
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        image_url = f'http://127.0.0.1:5000/uploads/{filename}'
        return jsonify({'message': 'Image uploaded successfully!', 'image_url': image_url}), 200

@app.route('/uploads/<filename>')
def serve_image(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

@app.route('/generate_content', methods=['POST'])
def generate_content():
    data = request.get_json()
    image_url = data.get('image_url')
    english_text = data.get('english_text')

    if not image_url or not english_text:
        return jsonify({'error': 'Image URL and text are required'}), 400

    try:
        model = genai.GenerativeModel('gemini-pro-vision')
        
        image_response = requests.get(image_url)
        if image_response.status_code != 200:
            return jsonify({'error': 'Failed to fetch image from URL'}), 400
        
        image_bytes = io.BytesIO(image_response.content)

        prompt_parts = [
            f"Based on the following product description: '{english_text}', and this image, generate a short, professional product description and three social media captions. The tone should be engaging and the captions should include relevant hashtags like #kalakaar and #artisan. Format the output with clear headings like 'Description:' and 'Captions:', and list the captions separately.",
            {'mime_type': 'image/jpeg', 'data': image_bytes.read()}
        ]

        response = model.generate_content(prompt_parts)
        
        generated_text = response.text
        parts = generated_text.split('Captions:')
        description = parts[0].replace('Description:', '').strip()
        captions_raw = parts[1].strip()
        
        generated_content = {
            'description': description,
            'caption': captions_raw
        }

        return jsonify(generated_content), 200
    except Exception as e:
        return jsonify({'error': f'Gemini content generation error: {str(e)}'}), 500

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)



# import os
# import io
# import requests
# import google.generativeai as genai
# from flask import Flask, request, jsonify, session, send_from_directory
# from flask_cors import CORS
# from werkzeug.security import generate_password_hash, check_password_hash
# from flask_sqlalchemy import SQLAlchemy
# from werkzeug.utils import secure_filename
# from dotenv import load_dotenv, find_dotenv
# import time

# # --- GOOGLE CLOUD IMPORTS ---
# # from google.cloud import speech
# # from google.cloud import translate_v2 as translate

# # Load environment variables from .env file
# load_dotenv(find_dotenv())

# # --- GOOGLE CLOUD CLIENT INITIALIZATION ---
# # The client automatically uses the GOOGLE_APPLICATION_CREDENTIALS environment variable
# # to authenticate with the service account key.
# # speech_client = speech.SpeechClient()
# # translate_client = translate.Client()

# app = Flask(__name__)
# CORS(app)

# # Database and Secret Key Configuration
# app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL') or 'sqlite:///db.sqlite'
# app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
# app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY') or 'a_super_secret_key'

# # File Upload Configuration
# UPLOAD_FOLDER = 'uploads'
# if not os.path.exists(UPLOAD_FOLDER):
#     os.makedirs(UPLOAD_FOLDER)
# app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# # Configure Google Gemini API
# genai.configure(api_key=os.environ.get('GEMINI_API_KEY'))

# # Initialize Database
# db = SQLAlchemy(app)

# # User model (must be defined before being used in routes)
# class User(db.Model):
#     id = db.Column(db.Integer, primary_key=True)
#     username = db.Column(db.String(80), unique=True, nullable=False)
#     password_hash = db.Column(db.String(256), nullable=False)

#     def set_password(self, password):
#         self.password_hash = generate_password_hash(password)

#     def check_password(self, password):
#         return check_password_hash(self.password_hash, password)

# # User Authentication Routes
# @app.route('/signup', methods=['POST'])
# def signup():
#     data = request.get_json()
#     username = data.get('username')
#     password = data.get('password')
#     if not username or not password:
#         return jsonify({'message': 'Username and password are required.'}), 400
#     if User.query.filter_by(username=username).first():
#         return jsonify({'message': 'Username already exists.'}), 409
#     new_user = User(username=username)
#     new_user.set_password(password)
#     db.session.add(new_user)
#     db.session.commit()
#     return jsonify({'message': 'User created successfully!'}), 201

# @app.route('/login', methods=['POST'])
# def login():
#     data = request.get_json()
#     user = User.query.filter_by(username=data.get('username')).first()
#     if user and user.check_password(data.get('password')):
#         session['user_id'] = user.id
#         return jsonify({'message': 'Login successful!', 'username': user.username}), 200
#     return jsonify({'message': 'Invalid credentials'}), 401

# @app.route('/logout', methods=['POST'])
# def logout():
#     session.pop('user_id', None)
#     return jsonify({'message': 'Logout successful!'}), 200

# # Main Project Routes
# @app.route('/translate', methods=['POST'])
# def translate_audio():
#     if 'audio' not in request.files:
#         return jsonify({'error': 'No audio file provided'}), 400

#     audio_file = request.files['audio']
    
#     # For demo purposes, return mock data
#     # In production, you would use Google Cloud Speech-to-Text and Translation APIs
#     punjabi_text = "ਮੇਰਾ ਨਾਮ ਹੈ ਅਤੇ ਮੈਂ ਇੱਕ ਕਲਾਕਾਰ ਹਾਂ"
#     english_text = "My name is and I am an artisan"
    
#     return jsonify({
#         'punjabi_text': punjabi_text,
#         'english_text': english_text
#     }), 200

# @app.route('/upload_image', methods=['POST'])
# def upload_image():
#     if 'image' not in request.files:
#         return jsonify({'error': 'No image file provided'}), 400
    
#     file = request.files['image']
#     if file.filename == '':
#         return jsonify({'error': 'No selected file'}), 400
    
#     if file:
#         filename = secure_filename(file.filename)
#         filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
#         file.save(filepath)
#         image_url = f'http://127.0.0.1:5000/uploads/{filename}'
#         return jsonify({'message': 'Image uploaded successfully!', 'image_url': image_url}), 200

# @app.route('/uploads/<filename>')
# def serve_image(filename):
#     return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

# @app.route('/generate_content', methods=['POST'])
# def generate_content():
#     data = request.get_json()
#     image_url = data.get('image_url')
#     english_text = data.get('english_text')

#     if not image_url or not english_text:
#         return jsonify({'error': 'Image URL and text are required'}), 400

#     try:
#         model = genai.GenerativeModel('gemini-pro-vision')
        
#         image_response = requests.get(image_url)
#         if image_response.status_code != 200:
#             return jsonify({'error': 'Failed to fetch image from URL'}), 400
        
#         image_bytes = io.BytesIO(image_response.content)

#         prompt_parts = [
#             f"Based on the following product description: '{english_text}', and this image, generate a short, professional product description and three social media captions. The tone should be engaging and the captions should include relevant hashtags like #kalakaar and #artisan. Format the output with clear headings like 'Description:' and 'Captions:', and list the captions separately.",
#             {'mime_type': 'image/jpeg', 'data': image_bytes.read()}
#         ]

#         response = model.generate_content(prompt_parts)
        
#         generated_text = response.text
#         parts = generated_text.split('Captions:')
#         description = parts[0].replace('Description:', '').strip()
#         captions_raw = parts[1].strip()
        
#         generated_content = {
#             'description': description,
#             'caption': captions_raw
#         }

#         return jsonify(generated_content), 200
#     except Exception as e:
#         return jsonify({'error': f'Gemini content generation error: {str(e)}'}), 500

# if __name__ == '__main__':
#     with app.app_context():
#         db.create_all()
#     app.run(debug=True)