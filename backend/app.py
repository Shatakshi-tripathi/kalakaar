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
import json
import traceback # Added for robust error logging

# --- GOOGLE CLOUD IMPORTS ---
from google.cloud import speech
from google.cloud import texttospeech
from google.oauth2 import service_account

# Load environment variables
load_dotenv(find_dotenv())

# Speech-to-Text and Text-to-Speech credentials
key_path = "credentials.json"
credentials = service_account.Credentials.from_service_account_file(key_path)
speech_client = speech.SpeechClient(credentials=credentials)
tts_client = texttospeech.TextToSpeechClient(credentials=credentials)

# Translation API Key
TRANSLATION_API_KEY = os.getenv("TRANSLATION_API_KEY")

# Define your Google Cloud Project ID and location
project_id = os.getenv("GOOGLE_CLOUD_PROJECT_ID")
location = os.getenv("GOOGLE_CLOUD_LOCATION", "global")
parent = f"projects/{project_id}/locations/{location}"

app = Flask(__name__)

# Database and Secret Key Configuration 
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL') or 'sqlite:///db.sqlite'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY') or 'a_super_secret_key_change_in_production'

# Session configuration - CRITICAL FIX FOR 401 ERROR
app.config['SESSION_COOKIE_SAMESITE'] = 'None' 
app.config['SESSION_COOKIE_SECURE'] = True      
app.config['SESSION_COOKIE_HTTPONLY'] = False 
app.config['SESSION_COOKIE_PATH'] = '/'
app.config['SESSION_COOKIE_DOMAIN'] = None
app.config['SESSION_COOKIE_NAME'] = 'session'
app.config['PERMANENT_SESSION_LIFETIME'] = 86400 

# Configure CORS - CRITICAL: Must support credentials
CORS(app, 
     supports_credentials=True, 
     origins=[
         "http://localhost:5173",
         "http://127.0.0.1:5173",
         "http://localhost:3000",
         "http://127.0.0.1:3000",
         "http://localhost:8080",
         "http://127.0.0.1:8080",
         "http://localhost:5001", 
         "http://127.0.0.1:5001"
     ],
     allow_headers=["Content-Type", "Authorization", "Cookie"],
     expose_headers=["Set-Cookie"],
     methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
     max_age=3600
)

# File Upload Configuration
UPLOAD_FOLDER = 'uploads'
AUDIO_FOLDER = 'audio_responses'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
MAX_FILE_SIZE = 50 * 1024 * 1024  

for folder in [UPLOAD_FOLDER, AUDIO_FOLDER]:
    if not os.path.exists(folder):
        os.makedirs(folder)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['AUDIO_FOLDER'] = AUDIO_FOLDER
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


class Conversation(db.Model):
    """Store conversation sessions"""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    session_id = db.Column(db.String(100), unique=True, nullable=False)
    conversation_data = db.Column(db.Text)
    current_step = db.Column(db.String(50))
    collected_info = db.Column(db.Text)
    is_complete = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'session_id': self.session_id,
            'current_step': self.current_step,
            'collected_info': json.loads(self.collected_info) if self.collected_info else {},
            'is_complete': self.is_complete,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


# ==================== CONVERSATION FLOW CONFIGURATION ====================

CONVERSATION_FLOW = [
    {
        "step": "greeting",
        "question_en": "Hello! I'm here to help you create amazing product listings. What type of craft do you make?",
        "question_pa": "ਸਤ ਸ੍ਰੀ ਅਕਾਲ! ਮੈਂ ਤੁਹਾਡੀ ਸ਼ਾਨਦਾਰ ਉਤਪਾਦ ਸੂਚੀਆਂ ਬਣਾਉਣ ਵਿੱਚ ਮਦਦ ਕਰਨ ਲਈ ਇੱਥੇ ਹਾਂ। ਤੁਸੀਂ ਕਿਸ ਤਰ੍ਹਾਂ ਦੇ ਦਸਤਕਾਰੀ ਕੰਮ ਕਰਦੇ ਹੋ?",
        "question_hi": "नमस्ते! मैं आपकी शानदार उत्पाद सूचियाँ बनाने में मदद करने के लिए यहाँ हूँ। आप किस तरह का दस्तकारी काम करते हैं?",
        "field": "craft_type",
        "required": True
    },
    {
        "step": "product_name",
        "question_en": "Great! What is the name of the product you want to showcase?",
        "question_pa": "ਬਹੁਤ ਵਧੀਆ! ਤੁਸੀਂ ਜੋ ਉਤਪਾਦ ਦਿਖਾਉਣਾ ਚਾਹੁੰਦੇ ਹੋ, ਉਸਦਾ ਨਾਮ ਕੀ ਹੈ?",
        "question_hi": "बहुत अच्छा! आप जो उत्पाद दिखाना चाहते हैं, उसका नाम क्या है?",
        "field": "product_name",
        "required": True
    },
    {
        "step": "materials",
        "question_en": "What materials did you use to make this product?",
        "question_pa": "ਇਸ ਉਤਪਾਦ ਨੂੰ ਬਣਾਉਣ ਲਈ ਤੁਸੀਂ ਕਿਹੜੀ ਸਮੱਗਰੀ ਦੀ ਵਰਤੋਂ ਕੀਤੀ?",
        "question_hi": "इस उत्पाद को बनाने के लिए आपने किस सामग्री का उपयोग किया?",
        "field": "materials",
        "required": True
    },
    {
        "step": "process",
        "question_en": "Can you briefly describe how you made it? What techniques did you use?",
        "question_pa": "ਕੀ ਤੁਸੀਂ ਸੰਖੇਪ ਵਿੱਚ ਦੱਸ ਸਕਦੇ ਹੋ ਕਿ ਤੁਸੀਂ ਇਸਨੂੰ ਕਿਵੇਂ ਬਣਾਇਆ? ਤੁਸੀਂ ਕਿਹੜੀਆਂ ਤਕਨੀਕਾਂ ਦੀ ਵਰਤੋਂ ਕੀਤੀ?",
        "question_hi": "क्या आप संक्षेप में बता सकते हैं कि आपने इसे कैसे बनाया? आपने कौन सी तकनीकों का उपयोग किया?",
        "field": "process",
        "required": True
    },
    {
        "step": "time_taken",
        "question_en": "How long did it take to make this product?",
        "question_pa": "ਇਸ ਉਤਪਾਦ ਨੂੰ ਬਣਾਉਣ ਵਿੱਚ ਕਿੰਨਾ ਸਮਾਂ ਲੱਗਿਆ?",
        "question_hi": "इस उत्पाद को बनाने में कितना समय लगा?",
        "field": "time_taken",
        "required": False
    },
    {
        "step": "special_features",
        "question_en": "What makes this product special or unique?",
        "question_pa": "ਇਸ ਉਤਪਾਦ ਨੂੰ ਖਾਸ ਜਾਂ ਵਿਲੱਖਣ ਕੀ ਬਣਾਉਂਦਾ ਹੈ?",
        "question_hi": "इस उत्पाद को विशेष या अद्वितीय क्या बनाता है?",
        "field": "special_features",
        "required": True
    },
    {
        "step": "dimensions",
        "question_en": "What are the dimensions or size of the product?",
        "question_pa": "ਉਤਪਾਦ ਦੇ ਆਯਾਮ ਜਾਂ ਆਕਾਰ ਕੀ ਹਨ?",
        "question_hi": "उत्पाद के आयाम या आकार क्या हैं?",
        "field": "dimensions",
        "required": False
    },
    {
        "step": "colors",
        "question_en": "What colors are available, or what colors did you use?",
        "question_pa": "ਕਿਹੜੇ ਰੰਗ ਉਪਲਬਧ ਹਨ, ਜਾਂ ਤੁਸੀਂ ਕਿਹੜੇ ਰੰਗ ਵਰਤੇ?",
        "question_hi": "कौन से रंग उपलब्ध हैं, या आपने कौन से रंग इस्तेमाल किए?",
        "field": "colors",
        "required": False
    },
    {
        "step": "price_range",
        "question_en": "What is the price or price range for this product?",
        "question_pa": "ਇਸ ਉਤਪਾਦ ਦੀ ਕੀਮਤ ਜਾਂ ਕੀਮਤ ਦੀ ਰੇਂਜ ਕੀ ਹੈ?",
        "question_hi": "इस उत्पाद की कीमत या मूल्य सीमा क्या है?",
        "field": "price_range",
        "required": False
    },
    {
        "step": "usage",
        "question_en": "How can customers use this product? What is it best for?",
        "question_pa": "ਗਾਹਕ ਇਸ ਉਤਪਾਦ ਦੀ ਵਰਤੋਂ ਕਿਵੇਂ ਕਰ ਸਕਦੇ ਹਨ? ਇਹ ਕਿਸ ਲਈ ਸਭ ਤੋਂ ਵਧੀਆ ਹੈ?",
        "question_hi": "ग्राहक इस उत्पाद का उपयोग कैसे कर सकते हैं? यह किसके लिए सबसे अच्छा है?",
        "field": "usage",
        "required": False
    },
    {
        "step": "completion",
        "question_en": "Perfect! I have all the information. Would you like to upload an image of your product now?",
        "question_pa": "ਸੰਪੂਰਨ! ਮੇਰੇ ਕੋਲ ਸਾਰੀ ਜਾਣਕਾਰੀ ਹੈ। ਕੀ ਤੁਸੀਂ ਹੁਣ ਆਪਣੇ ਉਤਪਾਦ ਦੀ ਤਸਵੀਰ ਅੱਪਲੋਡ ਕਰਨਾ ਚਾਹੋਗੇ?",
        "question_hi": "बिल्कुल सही! मेरे पास सारी जानकारी है। क्या आप अब अपने उत्पाद की तस्वीर अपलोड करना चाहेंगे?",
        "field": "image_confirmation",
        "required": False
    }
]


# ==================== HELPER FUNCTIONS ====================

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def get_current_user():
    user_id = session.get('user_id')
    if user_id:
        return User.query.get(user_id)
    return None


def translate_to_punjabi(english_text):
    """Translate English text to Punjabi"""
    try:
        url = "https://translation.googleapis.com/language/translate/v2"
        params = {
            'key': TRANSLATION_API_KEY,
            'q': english_text,
            'source': 'en',
            'target': 'pa',
            'format': 'text'
        }
        
        response = requests.post(url, params=params, timeout=10)
        
        if response.status_code == 200:
            result = response.json()
            return result['data']['translations'][0]['translatedText']
        print(f"[Translation Error] Status {response.status_code}: {response.text}")
        return None
    except Exception as e:
        print(f"Translation error: {str(e)}")
        return None


def translate_to_english(punjabi_text):
    """Translate Punjabi text to English"""
    try:
        url = "https://translation.googleapis.com/language/translate/v2"
        params = {
            'key': TRANSLATION_API_KEY,
            'q': punjabi_text,
            'source': 'pa',
            'target': 'en',
            'format': 'text'
        }
        
        response = requests.post(url, params=params, timeout=10)
        
        if response.status_code == 200:
            result = response.json()
            return result['data']['translations'][0]['translatedText']
        print(f"[Translation Error] Status {response.status_code}: {response.text}")
        return None
    except Exception as e:
        print(f"Translation error: {str(e)}")
        return None


def text_to_speech_punjabi(text, output_filename):
    """CRITICAL FIX: Converts text to speech, prioritizing dedicated Punjabi voice."""
    try:
        synthesis_input = texttospeech.SynthesisInput(text=text)
        
        # Priority 1: Dedicated Punjabi voice (Wavenet B)
        # Priority 2: High-quality Hindi voice (Wavenet D)
        voice_configs = [
            {
                "language_code": "pa-IN",
                "name": "pa-IN-Wavenet-B", 
                "ssml_gender": texttospeech.SsmlVoiceGender.FEMALE
            },
            {
                "language_code": "hi-IN",
                "name": "hi-IN-Wavenet-D",
                "ssml_gender": texttospeech.SsmlVoiceGender.FEMALE
            },
            {
                "language_code": "hi-IN",
                "name": "hi-IN-Standard-A",
                "ssml_gender": texttospeech.SsmlVoiceGender.FEMALE
            },
        ]
        
        response = None
        last_error = None
        
        for voice_config in voice_configs:
            try:
                voice = texttospeech.VoiceSelectionParams(
                    language_code=voice_config["language_code"],
                    name=voice_config.get("name"),
                    ssml_gender=voice_config["ssml_gender"]
                )
                
                audio_config = texttospeech.AudioConfig(
                    audio_encoding=texttospeech.AudioEncoding.MP3,
                    speaking_rate=0.9, 
                    pitch=0.0,
                    volume_gain_db=0.0
                )
                
                response = tts_client.synthesize_speech(
                    input=synthesis_input,
                    voice=voice,
                    audio_config=audio_config
                )
                
                print(f"[TTS] Success with voice: {voice_config.get('name', 'default')}")
                break
                
            except Exception as e:
                last_error = e
                print(f"[TTS] Voice {voice_config.get('name')} failed: {str(e)}")
                continue
        
        if not response:
            raise last_error or Exception("All voice configurations failed")
        
        output_path = os.path.join(app.config['AUDIO_FOLDER'], output_filename)
        
        with open(output_path, 'wb') as out:
            out.write(response.audio_content)
        
        print(f"[TTS] Audio saved: {output_path} ({len(response.audio_content)} bytes)")
        return output_filename
        
    except Exception as e:
        print(f"[TTS] Text-to-speech error: {str(e)}")
        return None


# ==================== AUTHENTICATION ROUTES ====================

@app.route('/api/signup', methods=['POST'])
def signup():
    try:
        data = request.get_json()
        
        required_fields = ['email', 'password']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'{field} is required'}), 400

        email = data.get('email')
        username = data.get('username') or email.split('@')[0]
        
        if User.query.filter_by(email=email).first():
            return jsonify({'error': 'Email already exists'}), 409
        
        if User.query.filter_by(username=username).first():
            return jsonify({'error': 'Username already exists'}), 409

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
        
        session['user_id'] = new_user.id
        session.modified = True
        
        print(f"[AUTH] User created and logged in: {new_user.email}, session_id: {session.get('user_id')}")
        
        return jsonify({
            'message': 'User created successfully!',
            'user': new_user.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        print(f"[AUTH] Signup error: {str(e)}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        email = data.get('email')
        password = data.get('password')
        
        print(f"[AUTH] Login attempt for: {email}")
        
        if not email or not password:
            return jsonify({'error': 'Email and password are required'}), 400
        
        user = User.query.filter_by(email=email).first()
        
        if user and user.check_password(password):
            session['user_id'] = user.id
            session.modified = True
            
            print(f"[AUTH] Login successful: {email}, session_id: {session.get('user_id')}")
            print(f"[AUTH] Session data: {dict(session)}")
            
            return jsonify({
                'message': 'Login successful!',
                'user': user.to_dict()
            }), 200
        
        print(f"[AUTH] Login failed: Invalid credentials for {email}")
        return jsonify({'error': 'Invalid credentials'}), 401
        
    except Exception as e:
        print(f"[AUTH] Login error: {str(e)}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/logout', methods=['POST'])
def logout():
    user_id = session.get('user_id')
    session.pop('user_id', None)
    session.modified = True
    print(f"[AUTH] User {user_id} logged out")
    return jsonify({'message': 'Logout successful!'}), 200


@app.route('/api/me', methods=['GET'])
def get_current_user_info():
    print(f"[AUTH] /api/me called - Session data: {dict(session)}")
    print(f"[AUTH] user_id in session: {session.get('user_id')}")
    
    user = get_current_user()
    if user:
        print(f"[AUTH] User found: {user.email}")
        return jsonify({'user': user.to_dict()}), 200
    
    print(f"[AUTH] No user found in session")
    return jsonify({'error': 'Not authenticated'}), 401


# DEBUG ENDPOINT - Remove in production
@app.route('/api/debug/session', methods=['GET'])
def debug_session():
    return jsonify({
        'session_data': dict(session),
        'user_id': session.get('user_id'),
        'has_user': get_current_user() is not None,
        'user_email': get_current_user().email if get_current_user() else None
    }), 200


# ==================== CONVERSATIONAL FLOW ROUTES ====================

@app.route('/api/conversation/start', methods=['POST'])
def start_conversation():
    """Start a new conversation session"""
    try:
        print(f"[CONV] Start conversation - Session: {dict(session)}")
        
        user = get_current_user()
        if not user:
            print(f"[CONV] No user found - user_id: {session.get('user_id')}")
            return jsonify({'error': 'Not authenticated'}), 401
        
        print(f"[CONV] User authenticated: {user.email}")
        
        session_id = f"conv_{user.id}_{int(time.time())}"
        
        conversation_check = Conversation.query.filter_by(session_id=session_id).first()
        if conversation_check:
             db.session.delete(conversation_check)
             db.session.commit()
        
        conversation = Conversation(
            user_id=user.id,
            session_id=session_id,
            current_step="greeting",
            collected_info=json.dumps({}),
            conversation_data=json.dumps([])
        )
        
        db.session.add(conversation)
        db.session.commit()
        
        first_question = CONVERSATION_FLOW[0]
        question_text = first_question.get('question_pa', first_question['question_en'])
        
        audio_filename = f"{session_id}_greeting.mp3"
        audio_file = text_to_speech_punjabi(question_text, audio_filename)
        
        print(f"[CONV] Conversation started: {session_id}")
        
        return jsonify({
            'session_id': session_id,
            'question': first_question['question_pa'],
            'question_en': first_question['question_en'],
            'step': 'greeting',
            'audio_url': f'/audio/{audio_filename}' if audio_file else None,
            'progress': 0
        }), 200
        
    except Exception as e:
        db.session.rollback()
        print(f"[CONV] Error starting conversation: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500


@app.route('/api/conversation/respond', methods=['POST'])
def respond_to_conversation():
    """Process user's audio response and ask next question"""
    try:
        user = get_current_user()
        if not user:
            return jsonify({'error': 'Not authenticated'}), 401
        
        session_id = request.form.get('session_id')
        
        if not session_id:
            return jsonify({'error': 'session_id is required'}), 400
        
        conversation = Conversation.query.filter_by(
            session_id=session_id,
            user_id=user.id
        ).first()
        
        if not conversation:
            return jsonify({'error': 'Conversation not found'}), 404
        
        if 'audio' not in request.files:
            return jsonify({'error': 'No audio file provided'}), 400
        
        audio_file = request.files['audio']
        
        audio_content = audio_file.read()
        audio = speech.RecognitionAudio(content=audio_content)
        
        config = speech.RecognitionConfig(
            encoding=speech.RecognitionConfig.AudioEncoding.WEBM_OPUS,
            language_code='pa-IN',
            enable_automatic_punctuation=True,
        )
        
        response = speech_client.recognize(config=config, audio=audio)
        
        punjabi_text = ""
        for result in response.results:
            punjabi_text += result.alternatives[0].transcript + " "
        
        punjabi_text = punjabi_text.strip()
        
        if not punjabi_text:
            return jsonify({'error': 'Could not understand the audio'}), 400
        
        # Translate to English
        english_text = translate_to_english(punjabi_text)
        
        # Get current step
        current_step_index = next(
            (i for i, s in enumerate(CONVERSATION_FLOW) if s['step'] == conversation.current_step),
            0
        )
        current_step = CONVERSATION_FLOW[current_step_index]
        
        # Save the response
        collected_info = json.loads(conversation.collected_info)
        collected_info[current_step['field']] = {
            'punjabi': punjabi_text,
            'english': english_text
        }
        
        # Update conversation data
        conv_data = json.loads(conversation.conversation_data)
        conv_data.append({
            'step': current_step['step'],
            'question': current_step['question_pa'],
            'answer_pa': punjabi_text,
            'answer_en': english_text,
            'timestamp': datetime.utcnow().isoformat()
        })
        
        conversation.collected_info = json.dumps(collected_info)
        conversation.conversation_data = json.dumps(conv_data)
        
        # Move to next step
        next_step_index = current_step_index + 1
        
        if next_step_index >= len(CONVERSATION_FLOW):
            # Conversation complete
            conversation.is_complete = True
            conversation.current_step = "completed"
            db.session.commit()
            
            return jsonify({
                'completed': True,
                'message': 'Conversation completed successfully!',
                'collected_info': collected_info,
                'progress': 100
            }), 200
        
        # Get next question
        next_step = CONVERSATION_FLOW[next_step_index]
        conversation.current_step = next_step['step']
        db.session.commit()
        
        # Generate audio for next question 
        next_question_text = next_step.get('question_pa', next_step['question_en'])
        audio_filename = f"{session_id}_{next_step['step']}.mp3"
        audio_file = text_to_speech_punjabi(next_question_text, audio_filename)
        
        progress = int((next_step_index / len(CONVERSATION_FLOW)) * 100)
        
        return jsonify({
            'completed': False,
            'user_response_pa': punjabi_text,
            'user_response_en': english_text,
            'next_question': next_step['question_pa'],
            'next_question_en': next_step['question_en'],
            'step': next_step['step'],
            'audio_url': f'/audio/{audio_filename}' if audio_file else None,
            'progress': progress
        }), 200
        
    except Exception as e:
        print(f"Error in conversation response: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500


@app.route('/api/conversation/<session_id>', methods=['GET'])
def get_conversation(session_id):
    """Get conversation details"""
    try:
        user = get_current_user()
        if not user:
            return jsonify({'error': 'Not authenticated'}), 401
        
        conversation = Conversation.query.filter_by(
            session_id=session_id,
            user_id=user.id
        ).first()
        
        if not conversation:
            return jsonify({'error': 'Conversation not found'}), 404
        
        return jsonify(conversation.to_dict()), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/audio/<filename>')
def serve_audio(filename):
    """Serve audio files"""
    try:
        return send_from_directory(
            app.config['AUDIO_FOLDER'], 
            filename,
            mimetype='audio/mpeg'
        )
    except FileNotFoundError:
        return jsonify({'error': 'Audio file not found'}), 404


# ==================== ORIGINAL ROUTES (RETAINED) ====================

@app.route('/api/transcribe', methods=['POST'])
def transcribe_audio():
    """Transcribe Punjabi audio to text"""
    try:
        if 'audio' not in request.files:
            return jsonify({'error': 'No audio file provided'}), 400

        audio_file = request.files['audio']
        
        if audio_file.filename == '':
            return jsonify({'error': 'No selected file'}), 400

        audio_content = audio_file.read()
        audio = speech.RecognitionAudio(content=audio_content)

        config = speech.RecognitionConfig(
            encoding=speech.RecognitionConfig.AudioEncoding.WEBM_OPUS,
            language_code='pa-IN',
            enable_automatic_punctuation=True,
        )

        response = speech_client.recognize(config=config, audio=audio)
        
        punjabi_text = ""
        for result in response.results:
            punjabi_text += result.alternatives[0].transcript + " "
        
        punjabi_text = punjabi_text.strip()

        if not punjabi_text:
            return jsonify({'error': 'Could not transcribe audio'}), 400

        return jsonify({'punjabi_text': punjabi_text}), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/translate', methods=['POST'])
def translate_text_old():
    """Translate Punjabi text to English"""
    try:
        data = request.get_json()
        punjabi_text = data.get('punjabi_text')
        
        if not punjabi_text:
            return jsonify({'error': 'punjabi_text is required'}), 400

        english_text = translate_to_english(punjabi_text)
        
        if not english_text:
            return jsonify({'error': 'Translation failed'}), 500

        user = get_current_user()
        if user:
            content = Content(
                user_id=user.id,
                punjabi_text=punjabi_text,
                english_text=english_text
            )
            db.session.add(content)
            db.session.commit()

        return jsonify({
            'punjabi_text': punjabi_text,
            'english_text': english_text
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/upload_image', methods=['POST'])
def upload_image():
    try:
        if 'image' not in request.files:
            return jsonify({'error': 'No image file provided'}), 400
        
        file = request.files['image']
        
        if file.filename == '':
            return jsonify({'error': 'No selected file'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'Invalid file type'}), 400
        
        timestamp = int(time.time())
        filename = f"{timestamp}_{secure_filename(file.filename)}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        
        file.save(filepath)
        
        base_url = os.getenv('BASE_URL', 'http://127.0.0.1:5001')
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
        
        session_id = data.get('session_id')
        image_url = data.get('image_url')
        english_text = data.get('english_text')

        if session_id:
            user = get_current_user()
            user_id = user.id if user else 1
            
            conversation = Conversation.query.filter_by(
                session_id=session_id,
                user_id=user_id
            ).first()
            
            if not conversation:
                return jsonify({'error': 'Conversation not found'}), 404
            
            collected_info = json.loads(conversation.collected_info)
            
            product_details = []
            for field, value in collected_info.items():
                if isinstance(value, dict) and 'english' in value:
                    product_details.append(f"{field.replace('_', ' ').title()}: {value['english']}")
            
            english_text = " | ".join(product_details)
        
        if not english_text:
            return jsonify({'error': 'English text or session_id is required'}), 400

        gemini_key = os.environ.get('GEMINI_API_KEY')
        if not gemini_key:
            return jsonify({'error': 'Gemini API key not configured'}), 500

        print(f"[CONTENT] Generating content for: {english_text[:100]}...")

        prompt = f"""Based on the following artisan product information: 

{english_text}

Generate:

1. A professional, engaging product description (3-4 sentences)
2. Three different social media captions:
    - Caption 1: Instagram-style (emotional, visual, with emojis)
    - Caption 2: Facebook-style (community-focused, storytelling)
    - Caption 3: LinkedIn-style (professional, craftsmanship-focused)

Format your response EXACTLY as follows:
Description:
[Your detailed product description here]

Captions:
1. [Instagram caption with emojis and hashtags like #kalakaar #handmade #artisan]
2. [Facebook caption with storytelling and hashtags]
3. [LinkedIn caption with professional tone and hashtags]"""

        models_to_try = [
            'models/gemini-2.0-flash-exp',
            'models/gemini-1.5-flash',
            'models/gemini-1.5-pro',
        ]
        
        response = None
        working_model = None
        
        for model_name in models_to_try:
            try:
                model = genai.GenerativeModel(model_name)
                
                if image_url:
                    try:
                        image_response = requests.get(image_url, timeout=10)
                        if image_response.status_code == 200:
                            image_bytes = io.BytesIO(image_response.content)
                            response = model.generate_content([
                                prompt,
                                {'mime_type': 'image/jpeg', 'data': image_bytes.read()}
                            ])
                        else:
                            response = model.generate_content(prompt)
                    except:
                        response = model.generate_content(prompt)
                else:
                    response = model.generate_content(prompt)
                
                if response and response.text:
                    working_model = model_name
                    break
            except Exception as e:
                print(f"[CONTENT] Model {model_name} failed: {str(e)}")
                continue
        
        if not response or not response.text:
            return jsonify({'error': 'Content generation failed'}), 500
        
        generated_text = response.text
        
        if 'Captions:' in generated_text:
            parts = generated_text.split('Captions:')
            description = parts[0].replace('Description:', '').strip()
            captions_raw = parts[1].strip()
        else:
            lines = generated_text.split('\n')
            description = ' '.join(lines[:3]) if len(lines) >= 3 else generated_text
            captions_raw = '\n'.join(lines[3:]) if len(lines) > 3 else "1. Authentic handmade craft #kalakaar #artisan\n2. Supporting local artisans #handmade\n3. Traditional craftsmanship #madewithlove"
        
        generated_content = {
            'description': description,
            'captions': captions_raw,
            'model_used': working_model
        }

        user = get_current_user()
        if user:
            try:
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

        return jsonify(generated_content), 200
        
    except Exception as e:
        print(f"[CONTENT] Error: {str(e)}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/conversation/generate', methods=['POST'])
def generate_from_conversation():
    """Generate content from conversation session"""
    try:
        data = request.get_json()
        session_id = data.get('session_id')
        image_url = data.get('image_url')
        
        if not session_id:
            return jsonify({'error': 'session_id is required'}), 400
        
        user = get_current_user()
        if not user:
            return jsonify({'error': 'Not authenticated'}), 401
        
        conversation = Conversation.query.filter_by(
            session_id=session_id,
            user_id=user.id
        ).first()
        
        if not conversation:
            return jsonify({'error': 'Conversation not found'}), 404
        
        if not conversation.is_complete:
            return jsonify({'error': 'Conversation is not complete yet'}), 400
        
        return generate_content()
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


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


# ==================== TEST ENDPOINTS ====================

@app.route('/api/test_translation', methods=['GET'])
def test_translation():
    try:
        if not TRANSLATION_API_KEY:
            return jsonify({'success': False, 'error': 'API key not found'}), 500

        test_text = "ਸਤ ਸ੍ਰੀ ਅਕਾਲ"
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
            return jsonify({
                'success': True,
                'original': test_text,
                'translated': result['data']['translations'][0]['translatedText']
            }), 200
        else:
            return jsonify({'success': False, 'error': response.json()}), response.status_code
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/test_tts', methods=['POST'])
def test_tts():
    try:
        data = request.get_json()
        text = data.get('text', 'ਸਤ ਸ੍ਰੀ ਅਕਾਲ')
        
        filename = f"test_tts_{int(time.time())}.mp3"
        audio_file = text_to_speech_punjabi(text, filename)
        
        if audio_file:
            return jsonify({
                'success': True,
                'audio_url': f'/audio/{audio_file}',
                'text': text
            }), 200
        else:
            return jsonify({'success': False, 'error': 'TTS generation failed'}), 500
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/test_gemini', methods=['GET'])
def test_gemini():
    try:
        gemini_key = os.environ.get('GEMINI_API_KEY')
        
        if not gemini_key:
            return jsonify({'success': False, 'error': 'API key not found'}), 500

        model = genai.GenerativeModel('gemini-2.0-flash-exp')
        response = model.generate_content("Say hello")
        
        if response.text:
            return jsonify({'success': True, 'response': response.text}), 200
        else:
            return jsonify({'success': False, 'error': 'No response'}), 500
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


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
    return jsonify({'error': 'File too large'}), 413


@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Route not found'}), 404


@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500


# ==================== STARTUP ====================

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        print("=" * 50)
        print("✓ Database tables created!")
        print("✓ Conversational AI enabled")
        print("✓ Authentication ENABLED")
        print("=" * 50)
        print("Server starting on http://127.0.0.1:5001")
    
    app.run(debug=True, host='0.0.0.0', port=5001)