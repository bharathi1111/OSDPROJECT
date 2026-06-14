"""
Django settings for the scam_detector backend.
"""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = 'django-insecure-replace-this-with-a-secure-string'
DEBUG = True
ALLOWED_HOSTS = ['*']

INSTALLED_APPS = [
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.staticfiles',
    'corsheaders',
    'rest_framework',
    'api',
]

MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.common.CommonMiddleware',
]

ROOT_URLCONF = 'scam_detector.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
            ],
        },
    },
]

WSGI_APPLICATION = 'scam_detector.wsgi.application'

DATABASES = {}

# Optional: Provide your Google Perspective API key via environment variable.
# If this is not set, the app will still work using keyword-only detection,
# but toxicity/spam/threat scores will remain 0.
PERSPECTIVE_API_KEY = "your-real-key"
MONGODB_URI = 'mongodb+srv://bharathiv714_db_user:3GCTwvWUjSg3NFJF@osdp.cnjuya6.mongodb.net/'
MONGODB_DB = 'scam_detector'

CORS_ALLOW_ALL_ORIGINS = True

STATIC_URL = '/static/'
