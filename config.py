import os
from dotenv import load_dotenv
from pathlib import Path

load_dotenv()

# Base directories
BASE_DIR = Path(__file__).resolve().parent
UPLOADS_DIR = BASE_DIR / 'uploads'
PDF_DIR = UPLOADS_DIR / 'pdf'
WORD_DIR = UPLOADS_DIR / 'word'
EXCEL_DIR = UPLOADS_DIR / 'excel'

# Ensure upload directories exist
for d in (PDF_DIR, WORD_DIR, EXCEL_DIR):
	os.makedirs(d, exist_ok=True)

# Allowed extensions mapping -> upload subfolder name
ALLOWED_EXTENSIONS = {
	'pdf': 'pdf',
	'doc': 'word',
	'docx': 'word',
	'xls': 'excel',
	'xlsx': 'excel',
}

# Mongo & app config
MONGO_URI = os.environ.get('MONGO_URI', 'mongodb://localhost:27017')
DB_NAME = os.environ.get('DB_NAME', 'urp_app')

# Max upload size (bytes) default 10 MB
MAX_CONTENT_LENGTH = int(os.environ.get('MAX_CONTENT_LENGTH', 10 * 1024 * 1024))

# Application settings
SECRET_KEY = os.environ.get('SECRET_KEY', 'change_this_to_a_secret')

