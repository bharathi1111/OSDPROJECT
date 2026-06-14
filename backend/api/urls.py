"""
API URL configuration for the scam detector backend.
"""
from django.urls import path
from .views import CheckSMSView, HistoryView, RegisterView, LoginView

urlpatterns = [
    path('check/', CheckSMSView.as_view(), name='check_sms'),
    path('history/', HistoryView.as_view(), name='scan_history'),
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', LoginView.as_view(), name='login'),
]
