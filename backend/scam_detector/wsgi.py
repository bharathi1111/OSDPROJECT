"""
WSGI configuration for the scam_detector backend.
"""
import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'scam_detector.settings')
application = get_wsgi_application()
