from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth.hashers import make_password
from .models import User, Session, Role, BusinessElement, AccessRule
from .serializers import UserSerializer, AccessRuleSerializer
from .utils import generate_jwt, generate_session_token
from datetime import datetime, timedelta
import bcrypt


@api_view(['POST'])
def register(request):
    email = request.data.get('email')
    password = request.data.get('password')
    password2 = request.data.get('password2')
    first_name = request.data.get('first_name')
    last_name = request.data.get('last_name')
    patronymic = request.data.get('patronymic', '')

    if not all([email, password, password2, first_name, last_name]):
        return Response({'error': 'Missing fields'}, status=status.HTTP_400_BAD_REQUEST)

    if password != password2:
        return Response({'error': 'Passwords do not match'}, status=status.HTTP_400_BAD_REQUEST)

    if User.objects.filter(email=email).exists():
        return Response({'error': 'Email already exists'}, status=status.HTTP_400_BAD_REQUEST)

    # берем роль по умолчанию user
    default_role = Role.objects.filter(name='user').first()

    user = User(
        email=email,
        first_name=first_name,
        last_name=last_name,
        patronymic=patronymic,
        role=default_role
    )
    user.set_password(password)
    user.save()

    return Response({'message': 'User created'}, status=status.HTTP_201_CREATED)


@api_view(['POST'])
def login(request):
    email = request.data.get('email')
    password = request.data.get('password')

    user = User.objects.filter(email=email, is_active=True).first()
    if not user or not user.check_password(password):
        return Response({'error': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)

    # создаем JWT
    jwt_token = generate_jwt(user.id)

    # создаем сессию
    session_token = generate_session_token()
    session = Session(
        user=user,
        session_token=session_token,
        expires_at=datetime.now() + timedelta(days=7)
    )
    session.save()

    response = Response({'message': 'Login successful', 'token': jwt_token})
    response.set_cookie('sessionid', session_token, httponly=True, max_age=7 * 24 * 60 * 60)
    return response


@api_view(['POST'])
def logout(request):
    session_token = request.COOKIES.get('sessionid')
    if session_token:
        Session.objects.filter(session_token=session_token).delete()
    response = Response({'message': 'Logged out'})
    response.delete_cookie('sessionid')
    return response


@api_view(['GET', 'PUT', 'DELETE'])
def profile(request):
    if not request.user:
        return Response({'error': 'Unauthorized'}, status=status.HTTP_401_UNAUTHORIZED)

    if request.method == 'GET':
        serializer = UserSerializer(request.user)
        return Response(serializer.data)

    elif request.method == 'PUT':
        # обновляем
        request.user.first_name = request.data.get('first_name', request.user.first_name)
        request.user.last_name = request.data.get('last_name', request.user.last_name)
        request.user.patronymic = request.data.get('patronymic', request.user.patronymic)
        request.user.save()
        return Response({'message': 'Profile updated'})

    elif request.method == 'DELETE':
        # удаление
        request.user.is_active = False
        request.user.save()
        # убиваем все сессии пользователя
        Session.objects.filter(user=request.user).delete()
        response = Response({'message': 'Account deactivated'})
        response.delete_cookie('sessionid')
        return response


@api_view(['GET', 'POST', 'PUT', 'DELETE'])
def rules(request):
    # только админ может смотреть и менять правила
    if not request.user or request.user.role.name != 'admin':
        return Response({'error': 'Forbidden'}, status=status.HTTP_403_FORBIDDEN)

    if request.method == 'GET':
        rules = AccessRule.objects.all()
        serializer = AccessRuleSerializer(rules, many=True)
        return Response(serializer.data)

    elif request.method == 'POST':
        # создаем правило
        serializer = AccessRuleSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# Mock-вьюхи для бизнес-объектов
@api_view(['GET'])
def products(request):
    if not request.user:
        return Response({'error': 'Unauthorized'}, status=status.HTTP_401_UNAUTHORIZED)

    # может ли пользователь читать товары
    rule = AccessRule.objects.filter(
        role=request.user.role,
        element__name='products'
    ).first()

    if not rule or not (rule.read_permission or rule.read_all_permission):
        return Response({'error': 'Forbidden'}, status=status.HTTP_403_FORBIDDEN)

    # mock-данные
    return Response([
        {'id': 1, 'name': 'Товар 1'},
        {'id': 2, 'name': 'Товар 2'},
    ])


@api_view(['POST'])
def products_create(request):
    if not request.user:
        return Response({'error': 'Unauthorized'}, status=status.HTTP_401_UNAUTHORIZED)

    rule = AccessRule.objects.filter(
        role=request.user.role,
        element__name='products'
    ).first()

    if not rule or not rule.create_permission:
        return Response({'error': 'Forbidden'}, status=status.HTTP_403_FORBIDDEN)

    return Response({'message': 'Product created (mock)'})