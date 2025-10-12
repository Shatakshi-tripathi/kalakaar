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
# from google.cloud import speech
# from google.cloud import translate  # Updated import for Translate v3
# from google.oauth2 import service_account

# # Load environment variables from .env file
# load_dotenv(find_dotenv())

# # 1. DEFINE the path to your JSON key file
# key_path = "credentials.json"
# credentials = service_account.Credentials.from_service_account_file(key_path)

# # Initialize Google Cloud clients with credentials
# speech_client = speech.SpeechClient(credentials=credentials)
# translate_client = translate.TranslationServiceClient(credentials=credentials)

# # Define your Google Cloud Project ID and location for Translation API
# project_id = os.getenv("GOOGLE_CLOUD_PROJECT_ID")
# location = os.getenv("GOOGLE_CLOUD_LOCATION", "global")
# parent = f"projects/{project_id}/locations/{location}"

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

# # User model
# class User(db.Model):
#     id = db.Column(db.Integer, primary_key=True)
#     username = db.Column(db.String(80), unique=True, nullable=False)
#     password_hash = db.Column(db.String(256), nullable=False)

#     def set_password(self, password):
#         self.password_hash = generate_password_hash(password)

#     def check_password(self, password):
#         return check_password_hash(self.password_hash, password)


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

# @app.route('/translate', methods=['POST'])
# def translate_audio():
#     if 'audio' not in request.files:
#         return jsonify({'error': 'No audio file provided'}), 400

#     audio_file = request.files['audio']

#     punjabi_text = ""
#     try:
#         # Create the audio object with the file content
#         audio = speech.RecognitionAudio(content=audio_file.read())

#         # Configure the recognition request for Punjabi
#         config = speech.RecognitionConfig(
#             encoding=speech.RecognitionConfig.AudioEncoding.WEBM_OPUS,
#             sample_rate_hertz=48000,
#             language_code='pa-IN',
#         )

#         # Transcribe the audio
#         response = speech_client.recognize(config=config, audio=audio)
#         for result in response.results:
#             punjabi_text += result.alternatives[0].transcript

#     except Exception as e:
#         return jsonify({'error': f'Google STT error: {str(e)}'}), 500

#     if not punjabi_text:
#         return jsonify({'error': 'Could not transcribe audio. The audio might be empty or in the wrong format.'}), 400

#     try:
#         # Use TranslationServiceClient for v3 API
#         response = translate_client.translate_text(
#             request={
#                 "parent": parent,
#                 "contents": [punjabi_text],
#                 "mime_type": "text/plain",
#                 "source_language_code": "pa",
#                 "target_language_code": "en",
#             }
#         )
#         english_text = response.translations[0].translated_text

#     except Exception as e:
#         return jsonify({'error': f'Google Translation API error: {str(e)}'}), 500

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
from datetime import datetime

# --- GOOGLE CLOUD IMPORTS ---
from google.cloud import speech
# NO LONGER NEED: from google.cloud import translate
from google.oauth2 import service_account

# Load environment variables
load_dotenv(find_dotenv())

# Speech-to-Text credentials (from credentials.json)
key_path = "credentials.json"
credentials = service_account.Credentials.from_service_account_file(key_path)
speech_client = speech.SpeechClient(credentials=credentials)

# Translation API Key (from .env)
TRANSLATION_API_KEY = os.getenv("TRANSLATION_API_KEY")

# Define your Google Cloud Project ID and location for Translation API
project_id = os.getenv("GOOGLE_CLOUD_PROJECT_ID")
location = os.getenv("GOOGLE_CLOUD_LOCATION", "global")
parent = f"projects/{project_id}/locations/{location}"

app = Flask(__name__)

# Configure CORS to allow requests from your frontend - INCLUDING port 8080
CORS(app, 
     supports_credentials=True, 
     origins=["http://localhost:5173", "http://localhost:3000", "http://localhost:8080", "http://127.0.0.1:8080"],
     allow_headers=["Content-Type"],
     methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"]
)

# Database and Secret Key Configuration
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL') or 'sqlite:///db.sqlite'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY') or 'a_super_secret_key_change_in_production'
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
app.config['SESSION_COOKIE_SECURE'] = False  # Set to True in production with HTTPS

# File Upload Configuration
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_FILE_SIZE

# Configure Google Gemini API
genai.configure(api_key=os.environ.get('GEMINI_API_KEY'))

# Initialize Database
db = SQLAlchemy(app)

# ==================== DATABASE MODELS ====================

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    first_name = db.Column(db.String(50))
    last_name = db.Column(db.String(50))
    phone = db.Column(db.String(20))
    location = db.Column(db.String(100))
    craft_type = db.Column(db.String(50))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'phone': self.phone,
            'location': self.location,
            'craft_type': self.craft_type,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class Content(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    punjabi_text = db.Column(db.Text)
    english_text = db.Column(db.Text)
    image_url = db.Column(db.String(255))
    generated_description = db.Column(db.Text)
    generated_captions = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'punjabi_text': self.punjabi_text,
            'english_text': self.english_text,
            'image_url': self.image_url,
            'generated_description': self.generated_description,
            'generated_captions': self.generated_captions,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


# ==================== HELPER FUNCTIONS ====================

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def get_current_user():
    user_id = session.get('user_id')
    if user_id:
        return User.query.get(user_id)
    return None


# ==================== AUTHENTICATION ROUTES ====================

@app.route('/api/signup', methods=['POST'])
def signup():
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['email', 'password']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'{field} is required'}), 400

        email = data.get('email')
        username = data.get('username') or email.split('@')[0]
        
        # Check if user already exists
        if User.query.filter_by(email=email).first():
            return jsonify({'error': 'Email already exists'}), 409
        
        if User.query.filter_by(username=username).first():
            return jsonify({'error': 'Username already exists'}), 409

        # Create new user
        new_user = User(
            username=username,
            email=email,
            first_name=data.get('firstName', ''),
            last_name=data.get('lastName', ''),
            phone=data.get('phone', ''),
            location=data.get('location', ''),
            craft_type=data.get('craftType', '')
        )
        new_user.set_password(data.get('password'))
        
        db.session.add(new_user)
        db.session.commit()
        
        # Auto-login after signup
        session['user_id'] = new_user.id
        
        return jsonify({
            'message': 'User created successfully!',
            'user': new_user.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@app.route('/api/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        email = data.get('email')
        password = data.get('password')
        
        if not email or not password:
            return jsonify({'error': 'Email and password are required'}), 400
        
        user = User.query.filter_by(email=email).first()
        
        if user and user.check_password(password):
            session['user_id'] = user.id
            return jsonify({
                'message': 'Login successful!',
                'user': user.to_dict()
            }), 200
        
        return jsonify({'error': 'Invalid credentials'}), 401
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/logout', methods=['POST'])
def logout():
    session.pop('user_id', None)
    return jsonify({'message': 'Logout successful!'}), 200


@app.route('/api/me', methods=['GET'])
def get_current_user_info():
    user = get_current_user()
    if user:
        return jsonify({'user': user.to_dict()}), 200
    return jsonify({'error': 'Not authenticated'}), 401


# ==================== MAIN APPLICATION ROUTES ====================

@app.route('/api/transcribe', methods=['POST'])
def transcribe_audio():
    """Transcribe Punjabi audio to text (without translation)"""
    try:
        if 'audio' not in request.files:
            print("ERROR: No audio file in request")
            return jsonify({'error': 'No audio file provided'}), 400

        audio_file = request.files['audio']
        
        if audio_file.filename == '':
            print("ERROR: Empty filename")
            return jsonify({'error': 'No selected file'}), 400

        punjabi_text = ""
        
        # Speech-to-Text: Punjabi audio to text
        try:
            audio_content = audio_file.read()
            print(f"Audio file size: {len(audio_content)} bytes")
            
            if len(audio_content) < 100:
                return jsonify({'error': 'Audio file is too small. Please record for at least 1 second.'}), 400
            
            audio = speech.RecognitionAudio(content=audio_content)

            # Try multiple configurations for better compatibility
            configs_to_try = [
                speech.RecognitionConfig(
                    encoding=speech.RecognitionConfig.AudioEncoding.WEBM_OPUS,
                    sample_rate_hertz=48000,
                    language_code='pa-IN',
                    enable_automatic_punctuation=True,
                    use_enhanced=True,
                ),
                speech.RecognitionConfig(
                    encoding=speech.RecognitionConfig.AudioEncoding.WEBM_OPUS,
                    language_code='pa-IN',
                    enable_automatic_punctuation=True,
                ),
                speech.RecognitionConfig(
                    encoding=speech.RecognitionConfig.AudioEncoding.OGG_OPUS,
                    language_code='pa-IN',
                    enable_automatic_punctuation=True,
                ),
            ]

            last_error = None
            for config in configs_to_try:
                try:
                    print(f"Trying config with encoding: {config.encoding}")
                    response = speech_client.recognize(config=config, audio=audio)
                    
                    if response.results:
                        for result in response.results:
                            punjabi_text += result.alternatives[0].transcript + " "
                        break
                except Exception as e:
                    last_error = e
                    print(f"Config failed: {str(e)}")
                    continue
            
            if not punjabi_text and last_error:
                raise last_error
                
            punjabi_text = punjabi_text.strip()

        except Exception as e:
            error_msg = str(e)
            print(f"Speech recognition error: {error_msg}")
            
            # Provide more helpful error messages
            if "quota" in error_msg.lower():
                return jsonify({'error': 'API quota exceeded. Please check your Google Cloud billing.'}), 500
            elif "credentials" in error_msg.lower():
                return jsonify({'error': 'Authentication error. Please check credentials.json file.'}), 500
            else:
                return jsonify({'error': f'Speech recognition error: {error_msg}'}), 500

        if not punjabi_text:
            return jsonify({'error': 'Could not transcribe audio. Please speak clearly in Punjabi and try again.'}), 400

        print(f"Transcribed text: {punjabi_text}")
        return jsonify({
            'punjabi_text': punjabi_text
        }), 200

    except Exception as e:
        print(f"Server error: {str(e)}")
        return jsonify({'error': f'Server error: {str(e)}'}), 500


@app.route('/api/translate', methods=['POST'])
def translate_text():
    """Translate Punjabi text to English using Cloud Translation API with API key"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No JSON data provided'}), 400
            
        punjabi_text = data.get('punjabi_text')
        
        if not punjabi_text:
            return jsonify({'error': 'punjabi_text field is required'}), 400
        
        if not punjabi_text.strip():
            return jsonify({'error': 'punjabi_text cannot be empty'}), 400

        # Check if API key is configured
        if not TRANSLATION_API_KEY:
            return jsonify({'error': 'Translation API key not configured'}), 500

        print(f"[TRANSLATE] Input: {punjabi_text[:50]}...")

        # Use Google Cloud Translation API v2 with API key
        try:
            url = "https://translation.googleapis.com/language/translate/v2"
            
            params = {
                'key': TRANSLATION_API_KEY,
                'q': punjabi_text,
                'source': 'pa',  # Punjabi
                'target': 'en',  # English
                'format': 'text'
            }
            
            print(f"[TRANSLATE] Calling Translation API...")
            response = requests.post(url, params=params, timeout=10)
            
            # Check for API errors
            if response.status_code != 200:
                error_data = response.json() if response.text else {}
                error_message = error_data.get('error', {}).get('message', 'Unknown error')
                print(f"[TRANSLATE] API Error: {response.status_code} - {error_message}")
                
                if response.status_code == 403:
                    return jsonify({
                        'error': 'API key invalid or lacks permissions',
                        'details': error_message
                    }), 403
                elif response.status_code == 400:
                    return jsonify({
                        'error': 'Bad request',
                        'details': error_message
                    }), 400
                else:
                    return jsonify({
                        'error': 'Translation failed',
                        'details': error_message
                    }), response.status_code
            
            # Parse successful response
            result = response.json()
            
            if 'data' not in result or 'translations' not in result['data']:
                print(f"[TRANSLATE] Unexpected response format: {result}")
                return jsonify({'error': 'Invalid translation response format'}), 500
            
            english_text = result['data']['translations'][0]['translatedText']
            
            print(f"[TRANSLATE] Output: {english_text[:50]}...")

        except requests.Timeout:
            print(f"[TRANSLATE] Request timeout")
            return jsonify({'error': 'Translation request timed out'}), 504
        except requests.RequestException as e:
            print(f"[TRANSLATE] Request error: {str(e)}")
            return jsonify({'error': f'Translation request failed: {str(e)}'}), 500
        except (KeyError, IndexError) as e:
            print(f"[TRANSLATE] Response parsing error: {str(e)}")
            return jsonify({'error': 'Could not parse translation response'}), 500

        # Save to database if user is logged in
        user = get_current_user()
        if user:
            try:
                content = Content(
                    user_id=user.id,
                    punjabi_text=punjabi_text,
                    english_text=english_text
                )
                db.session.add(content)
                db.session.commit()
            except Exception as db_error:
                print(f"[TRANSLATE] DB error: {str(db_error)}")
                db.session.rollback()

        return jsonify({
            'punjabi_text': punjabi_text,
            'english_text': english_text,
            'success': True
        }), 200

    except Exception as e:
        print(f"[TRANSLATE] Unexpected error: {str(e)}")
        return jsonify({
            'error': 'Server error',
            'details': str(e)
        }), 500


# ==================== ADD TEST ENDPOINT ====================

@app.route('/api/test_translation', methods=['GET'])
def test_translation():
    """Test endpoint to verify Translation API key works"""
    try:
        if not TRANSLATION_API_KEY:
            return jsonify({
                'success': False,
                'error': 'TRANSLATION_API_KEY not found in environment variables'
            }), 500

        # Test with a simple Punjabi phrase
        test_text = "ਸਤ ਸ੍ਰੀ ਅਕਾਲ"  # Hello in Punjabi
        
        url = "https://translation.googleapis.com/language/translate/v2"
        params = {
            'key': TRANSLATION_API_KEY,
            'q': test_text,
            'source': 'pa',
            'target': 'en',
            'format': 'text'
        }
        
        response = requests.post(url, params=params, timeout=10)
        
        if response.status_code == 200:
            result = response.json()
            translated = result['data']['translations'][0]['translatedText']
            return jsonify({
                'success': True,
                'original': test_text,
                'translated': translated,
                'message': 'Translation API is working correctly!'
            }), 200
        else:
            error_data = response.json() if response.text else {}
            return jsonify({
                'success': False,
                'status_code': response.status_code,
                'error': error_data
            }), response.status_code
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500



@app.route('/api/upload_image', methods=['POST'])
def upload_image():
    try:
        if 'image' not in request.files:
            return jsonify({'error': 'No image file provided'}), 400
        
        file = request.files['image']
        
        if file.filename == '':
            return jsonify({'error': 'No selected file'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'Invalid file type. Allowed types: png, jpg, jpeg, gif, webp'}), 400
        
        # Generate unique filename
        timestamp = int(time.time())
        original_filename = secure_filename(file.filename)
        filename = f"{timestamp}_{original_filename}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        
        file.save(filepath)
        
        # Use environment variable for base URL in production
        base_url = os.getenv('BASE_URL', 'http://127.0.0.1:5000')
        image_url = f'{base_url}/uploads/{filename}'
        
        return jsonify({
            'message': 'Image uploaded successfully!',
            'image_url': image_url,
            'filename': filename
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Upload error: {str(e)}'}), 500


@app.route('/uploads/<filename>')
def serve_image(filename):
    try:
        return send_from_directory(app.config['UPLOAD_FOLDER'], filename)
    except FileNotFoundError:
        return jsonify({'error': 'File not found'}), 404


@app.route('/api/generate_content', methods=['POST'])
def generate_content():
    """Generate product description and captions using Gemini"""
    try:
        data = request.get_json()
        image_url = data.get('image_url')
        english_text = data.get('english_text')

        if not english_text:
            return jsonify({'error': 'English text is required'}), 400

        # Check if Gemini API key is configured
        gemini_key = os.environ.get('GEMINI_API_KEY')
        if not gemini_key:
            return jsonify({'error': 'Gemini API key not configured'}), 500

        print(f"[CONTENT] Generating content for: {english_text[:50]}...")
        if image_url:
            print(f"[CONTENT] With image: {image_url}")

        # Create the prompt
        prompt = f"""Based on the following artisan product description: '{english_text}', generate:

1. A professional product description (2-3 sentences, engaging and suitable for e-commerce)
2. Three different social media captions (each 1-2 sentences with relevant hashtags)

Format your response EXACTLY as follows:
Description:
[Your product description here]

Captions:
1. [First caption with hashtags]
2. [Second caption with hashtags]
3. [Third caption with hashtags]

Make sure to include hashtags like #kalakaar, #artisan, #handmade, and other relevant ones."""

        # Use Gemini 2.5 models (available in your API key)
        models_to_try = [
            'models/gemini-2.5-flash',  # Fast and efficient
            'models/gemini-2.5-flash-preview-05-20',
            'models/gemini-2.5-pro-preview-03-25',  # More powerful
        ]
        
        response = None
        last_error = None
        working_model = None
        
        for model_name in models_to_try:
            try:
                print(f"[CONTENT] Trying model: {model_name}")
                model = genai.GenerativeModel(model_name)
                
                if image_url:
                    # Try with image
                    try:
                        image_response = requests.get(image_url, timeout=10)
                        if image_response.status_code != 200:
                            print(f"[CONTENT] Failed to fetch image")
                            continue
                        
                        image_bytes = io.BytesIO(image_response.content)
                        response = model.generate_content([
                            prompt,
                            {'mime_type': 'image/jpeg', 'data': image_bytes.read()}
                        ])
                        
                    except Exception as img_error:
                        print(f"[CONTENT] Image processing error: {str(img_error)}")
                        # Try without image
                        response = model.generate_content(prompt)
                else:
                    # Text only
                    response = model.generate_content(prompt)
                
                # Check if response is valid
                if response and response.text:
                    working_model = model_name
                    print(f"[CONTENT] ✓ Success with model: {model_name}")
                    break
                    
            except Exception as e:
                last_error = e
                error_msg = str(e)
                print(f"[CONTENT] ✗ Model {model_name} failed: {error_msg}")
                
                # Don't try more models if it's an API key issue
                if "api key" in error_msg.lower() or "invalid" in error_msg.lower():
                    return jsonify({
                        'error': 'Invalid Gemini API key',
                        'details': 'Please generate a new API key at https://aistudio.google.com/app/apikey'
                    }), 403
                
                continue
        
        # If no model worked
        if not response or not response.text:
            error_msg = str(last_error) if last_error else "All models failed"
            print(f"[CONTENT] All models failed. Last error: {error_msg}")
            return jsonify({
                'error': 'Content generation failed',
                'details': error_msg,
                'solution': 'Please generate a new Gemini API key at https://aistudio.google.com/app/apikey'
            }), 500
        
        # Parse the generated text
        generated_text = response.text
        print(f"[CONTENT] Generated {len(generated_text)} characters")
        
        # Split by "Captions:" to separate description and captions
        if 'Captions:' in generated_text:
            parts = generated_text.split('Captions:')
            description = parts[0].replace('Description:', '').strip()
            captions_raw = parts[1].strip()
        else:
            # Fallback if format is not as expected
            lines = generated_text.split('\n')
            description = ' '.join(lines[:3]) if len(lines) >= 3 else generated_text
            captions_raw = '\n'.join(lines[3:]) if len(lines) > 3 else "1. Authentic handmade craft #kalakaar #artisan\n2. Supporting local artisans #handmade\n3. Traditional craftsmanship #madewithlove"
            print("[CONTENT] Used fallback caption format")
        
        generated_content = {
            'description': description,
            'captions': captions_raw,
            'model_used': working_model
        }

        # Save to database if user is logged in
        user = get_current_user()
        if user:
            try:
                content = Content.query.filter_by(
                    user_id=user.id,
                    english_text=english_text
                ).first()
                
                if content:
                    content.image_url = image_url
                    content.generated_description = description
                    content.generated_captions = captions_raw
                else:
                    content = Content(
                        user_id=user.id,
                        english_text=english_text,
                        image_url=image_url,
                        generated_description=description,
                        generated_captions=captions_raw
                    )
                    db.session.add(content)
                
                db.session.commit()
            except Exception as db_error:
                print(f"[CONTENT] DB error: {str(db_error)}")
                db.session.rollback()

        print("[CONTENT] ✓ Content generation successful")
        return jsonify(generated_content), 200
        
    except Exception as e:
        print(f"[CONTENT] Unexpected error: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'error': 'Server error',
            'details': str(e)
        }), 500


# ==================== TEST ENDPOINTS ====================

@app.route('/api/test_gemini', methods=['GET'])
def test_gemini():
    """Test which Gemini models are available"""
    try:
        gemini_key = os.environ.get('GEMINI_API_KEY')
        
        if not gemini_key:
            return jsonify({
                'success': False,
                'error': 'GEMINI_API_KEY not found in .env file'
            }), 500

        results = []
        models_to_test = [
            'gemini-1.5-flash',
            'gemini-1.5-pro',
            'gemini-pro',
            'gemini-pro-vision'
        ]
        
        for model_name in models_to_test:
            try:
                model = genai.GenerativeModel(model_name)
                response = model.generate_content("Say hello in one word")
                
                if response.text:
                    results.append({
                        'model': model_name,
                        'status': 'working',
                        'response': response.text
                    })
                else:
                    results.append({
                        'model': model_name,
                        'status': 'empty_response'
                    })
            except Exception as e:
                results.append({
                    'model': model_name,
                    'status': 'failed',
                    'error': str(e)
                })
        
        working_models = [r for r in results if r['status'] == 'working']
        
        return jsonify({
            'success': len(working_models) > 0,
            'working_models': [r['model'] for r in working_models],
            'all_results': results,
            'message': f'Found {len(working_models)} working model(s)' if working_models else 'No models working - please regenerate API key'
        }), 200
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/list_gemini_models', methods=['GET'])
def list_gemini_models():
    """List all available Gemini models for your API key"""
    try:
        models = genai.list_models()
        available = []
        
        for model in models:
            available.append({
                'name': model.name,
                'display_name': model.display_name,
                'description': getattr(model, 'description', 'No description'),
                'supported_methods': model.supported_generation_methods
            })
        
        return jsonify({
            'success': True,
            'count': len(available),
            'models': available
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'message': 'Could not list models. API key might be invalid.'
        }), 500
@app.route('/api/content/<int:content_id>', methods=['DELETE'])
def delete_content(content_id):
    user = get_current_user()
    if not user:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        content = Content.query.filter_by(id=content_id, user_id=user.id).first()
        if not content:
            return jsonify({'error': 'Content not found'}), 404
        
        db.session.delete(content)
        db.session.commit()
        return jsonify({'message': 'Content deleted successfully'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ==================== HEALTH CHECK ====================

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.utcnow().isoformat()
    }), 200


# ==================== ERROR HANDLERS ====================

@app.errorhandler(413)
def request_entity_too_large(error):
    return jsonify({'error': 'File too large. Maximum size is 10MB'}), 413


@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Route not found'}), 404


@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500


# ==================== APPLICATION STARTUP ====================

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        print("Database tables created successfully!")
        print("Server starting on http://127.0.0.1:5001")
    
    app.run(debug=True, host='0.0.0.0', port=5001)



