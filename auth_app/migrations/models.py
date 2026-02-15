from django.db import models
import bcrypt
import jwt
from datetime import datetime, timedelta
from django.conf import settings


class User(models.Model):
    email = models.EmailField(unique=True)
    password_hash = models.CharField(max_length=255)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    patronymic = models.CharField(max_length=100, blank=True, null=True)
    is_active = models.BooleanField(default=True)
    role = models.ForeignKey('Role', on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def set_password(self, raw_password):
        salt = bcrypt.gensalt()
        self.password_hash = bcrypt.hashpw(raw_password.encode('utf-8'), salt).decode('utf-8')

    def check_password(self, raw_password):
        return bcrypt.checkpw(raw_password.encode('utf-8'), self.password_hash.encode('utf-8'))


class Role(models.Model):
    name = models.CharField(max_length=50, unique=True)  # admin, manager, user, guest


class BusinessElement(models.Model):
    name = models.CharField(max_length=100, unique=True)  # users, products, orders, rules


class AccessRule(models.Model):
    role = models.ForeignKey(Role, on_delete=models.CASCADE)
    element = models.ForeignKey(BusinessElement, on_delete=models.CASCADE)

    # права на чтение
    read_permission = models.BooleanField(default=False)  # читать свои
    read_all_permission = models.BooleanField(default=False)  # читать все

    # права на создание
    create_permission = models.BooleanField(default=False)

    # права на обновление
    update_permission = models.BooleanField(default=False)  # обновлять свои
    update_all_permission = models.BooleanField(default=False)  # обновлять все

    # права на удаление
    delete_permission = models.BooleanField(default=False)  # удалять свои
    delete_all_permission = models.BooleanField(default=False)  # удалять все

    class Meta:
        unique_together = ('role', 'element')


class Session(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    session_token = models.CharField(max_length=255, unique=True)
    expires_at = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)

    def is_valid(self):
        return self.expires_at > datetime.now()