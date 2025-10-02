import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Gmail API Configuration
    GMAIL_CREDENTIALS_FILE = os.getenv('GMAIL_CREDENTIALS_FILE', 'credentials.json')
    GMAIL_TOKEN_FILE = os.getenv('GMAIL_TOKEN_FILE', 'token.json')
    GMAIL_EMAIL = os.getenv('GMAIL_EMAIL', 'ticket_digital@mail.mercadona.com')
    
    # Flask Configuration
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    FLASK_ENV = os.getenv('FLASK_ENV', 'development')
    DEBUG = os.getenv('FLASK_DEBUG', 'True').lower() == 'true'
    
    # Database Configuration
    DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///mercadona_tickets.db')
    
    # File paths
    UPLOAD_FOLDER = 'uploads'
    REPORTS_FOLDER = 'reports'

