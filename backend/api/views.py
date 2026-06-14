"""
API views for checking SMS content and returning scan history.
Keyword-based scam detection (Perspective API is optional).
"""
import requests
from django.conf import settings
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .models import save_scan, get_recent_scans, save_user, verify_user

SCAM_KEYWORDS = [
    'won',
    'prize',
    'click here',
    'verify your account',
    'urgent',
    'otp',
    'bank',
    'free',
    'lottery',
    'claim now',
    'congratulations',
    'winner',
    'reward',
    'account suspended',
    'verify now',
]

URL_PATTERNS = ['http://', 'https://', 'bit.ly', 'tinyurl']


class CheckSMSView(APIView):
    """Handle SMS text scans and return a scam detection verdict."""

    def post(self, request):
        sms_text = request.data.get('text', '')
        if not isinstance(sms_text, str) or not sms_text.strip():
            return Response({'error': 'Text is required.'}, status=status.HTTP_400_BAD_REQUEST)

        text = sms_text.strip()
        lower_text = text.lower()
        red_flags = 0

        # Check for scam keywords
        for keyword in SCAM_KEYWORDS:
            if keyword in lower_text:
                red_flags += 1

        # Check for suspicious URLs
        for pattern in URL_PATTERNS:
            if pattern in lower_text:
                red_flags += 1

        api_scores = {
            'toxicity': 0.0,
            'spam': 0.0,
            'threat': 0.0,
        }

        if settings.PERSPECTIVE_API_KEY and settings.PERSPECTIVE_API_KEY != 'YOUR_KEY_HERE':
            try:
                perspective_url = (
                    'https://commentanalyzer.googleapis.com/v1alpha1/comments:analyze'
                )
                payload = {
                    'comment': {'text': text},
                    'requestedAttributes': {
                        'TOXICITY': {},
                        'SPAM': {},
                        'THREAT': {},
                    },
                }
                response = requests.post(
                    f'{perspective_url}?key={settings.PERSPECTIVE_API_KEY}',
                    json=payload,
                    timeout=10,
                )
                response.raise_for_status()
                response_data = response.json()
                attribute_scores = response_data.get('attributeScores', {})

                for key, score_key in [('TOXICITY', 'toxicity'), ('SPAM', 'spam'), ('THREAT', 'threat')]:
                    score_value = 0.0
                    attribute = attribute_scores.get(key, {})
                    summary_score = attribute.get('summaryScore', {})
                    if isinstance(summary_score, dict):
                        score_value = float(summary_score.get('value', 0.0))
                    api_scores[score_key] = score_value
            except Exception:
                api_scores = {
                    'toxicity': 0.0,
                    'spam': 0.0,
                    'threat': 0.0,
                }

        score = api_scores['spam'] * 0.5 + api_scores['toxicity'] * 0.3 + red_flags * 0.05
        verdict = 'SCAM' if score > 0.5 or red_flags >= 2 else 'SAFE'

        save_scan(text, verdict, score, red_flags, api_scores)

        return Response(
            {
                'verdict': verdict,
                'score': round(score, 4),
                'red_flags': red_flags,
                'api_scores': api_scores,
            }
        )


class HistoryView(APIView):
    """Return the last 10 scan records from MongoDB."""

    def get(self, request):
        try:
            scans = get_recent_scans(limit=10)
            for scan in scans:
                created = scan.get('created_at')
                if hasattr(created, 'isoformat'):
                    scan['created_at'] = created.isoformat()
                else:
                    scan['created_at'] = str(created)
            return Response({'history': scans})
        except Exception as e:
            return Response(
                {'history': [], 'error': f'Database error: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class RegisterView(APIView):
    """Register a new user."""

    def post(self, request):
        username = request.data.get('username', '').strip()
        password = request.data.get('password', '').strip()

        if not username or not password:
            return Response(
                {'error': 'Username and password are required.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        success, message = save_user(username, password)
        if success:
            return Response({'message': message}, status=status.HTTP_201_CREATED)
        else:
            return Response({'error': message}, status=status.HTTP_400_BAD_REQUEST)


class LoginView(APIView):
    """Login user."""

    def post(self, request):
        username = request.data.get('username', '').strip()
        password = request.data.get('password', '').strip()

        if not username or not password:
            return Response(
                {'error': 'Username and password are required.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        if verify_user(username, password):
            return Response({'message': 'Login successful', 'username': username})
        else:
            return Response(
                {'error': 'Invalid credentials.'},
                status=status.HTTP_401_UNAUTHORIZED
            )
