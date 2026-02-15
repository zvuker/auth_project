from django.utils.deprecation import MiddlewareMixin
from .models import Session, User
import jwt
from django.conf import settings


class AuthMiddleware(MiddlewareMixin):
    def process_request(self, request):
        request.user = None
        auth_header = request.META.get('HTTP_AUTHORIZATION', '')

        # токен из заголовка
        if auth_header.startswith('Bearer '):
            token = auth_header[7:]
            try:
                payload = jwt.decode(token, settings.SECRET_KEY, algorithms=['HS256'])
                user_id = payload.get('user_id')
                if user_id:
                    request.user = User.objects.filter(id=user_id, is_active=True).first()
            except jwt.ExpiredSignatureError:
                pass  # молча игнорируем просрочку
            except jwt.InvalidTokenError:
                pass

        # если не jwt, пробуем сессию из куки
        if not request.user:
            session_token = request.COOKIES.get('sessionid')
            if session_token:
                session = Session.objects.filter(session_token=session_token, expires_at__gt=datetime.now()).first()
                if session:
                    request.user = session.user