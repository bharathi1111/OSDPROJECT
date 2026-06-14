"""
Top-level URL configuration for the scam_detector backend.
"""
from django.urls import path, include

urlpatterns = [
    path('api/', include('api.urls')),
]
