import jwt
from datetime import datetime, timedelta
from django.conf import settings

def generate_jwt(user_id):
    payload = {
        'user_id': user_id,
        'exp': datetime.utcnow() + timedelta(hours=24),
        'iat': datetime.utcnow()
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm='HS256')

def generate_session_token():
    import secrets
    return secrets.token_urlsafe(32)