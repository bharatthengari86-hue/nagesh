"""
Django settings for Snehasadan Foundation donation backend.
"""

from pathlib import Path
import os

BASE_DIR = Path(__file__).resolve().parent.parent

# ⚠️ CHANGE THIS before going live — keep it secret, use env variable in production
SECRET_KEY = 'django-insecure-CHANGE-THIS-KEY'

DEBUG = True  # Set to False in production

ALLOWED_HOSTS = ['127.0.0.1', 'localhost']  # add your domain when you deploy

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'rest_framework',
    'corsheaders',
    'core',
]

MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',  # must be near the top
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'backend.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'core' / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'backend.wsgi.application'

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'Asia/Kolkata'
USE_I18N = True
USE_TZ = True

STATIC_URL = 'static/'
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# ---------------- CORS ----------------
# Replace with the URL where your HTML/JS frontend runs
CORS_ALLOWED_ORIGINS = [
    "http://127.0.0.1:5500",
    "http://localhost:5500",
]
# While testing locally you can temporarily use CORS_ALLOW_ALL_ORIGINS = True

# ---------------- Razorpay ----------------
# ⚠️ Replace with your real keys from Razorpay Dashboard > Settings > API Keys
RAZORPAY_KEY_ID = "YOUR_RAZORPAY_KEY_ID"
RAZORPAY_KEY_SECRET = "YOUR_RAZORPAY_KEY_SECRET"

# ---------------- Foundation Details (used on the receipt) ----------------
FOUNDATION_NAME = "Amar Prerna Foundation Nashik"
FOUNDATION_ACCOUNT_NO = "27850200001121"
FOUNDATION_12A_NO = "YOUR_12A_NUMBER"
FOUNDATION_80G_NO = "YOUR_80G_NUMBER"
FOUNDATION_LOGO_URL = "https://yourdomain.com/static/logo.png"  # host your logo somewhere public

# Base URL of THIS backend, used to build the receipt page link sent in email
# Change to your live domain once deployed, e.g. "https://api.snehasadanfoundation.org"
SITE_URL = "http://127.0.0.1:8000"

# ---------------- Email (Gmail SMTP) ----------------
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
# ⚠️ Use a Gmail "App Password", not your normal Gmail password
# Create one at: Google Account > Security > 2-Step Verification > App Passwords
EMAIL_HOST_USER = os.getenv('EMAIL_HOST_USER', 'snehsadanfoundation@gmail.com')
EMAIL_HOST_PASSWORD = os.getenv('EMAIL_HOST_PASSWORD', '')
DEFAULT_FROM_EMAIL = 'Snehasadan Foundation <snehsadanfoundation@gmail.com>'
