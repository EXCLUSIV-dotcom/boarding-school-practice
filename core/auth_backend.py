# core/auth_backend.py
import hashlib
from django.contrib.auth.backends import BaseBackend
from django.contrib.auth.models import User
from .models import UserApp

class UserAppBackend(BaseBackend):
    def authenticate(self, request, username=None, password=None):
        try:
            user_app = UserApp.objects.get(username=username)
            hashed_input = hashlib.sha256(password.encode()).hexdigest()
            if hashed_input == user_app.password_hash.strip():
                # Создаём пользователя Django, но НЕ сохраняем в БД
                user = User(username=username)
                user.id = user_app.id  # чтобы get_user работал
                user.is_staff = True
                user.is_superuser = (user_app.role.name == 'admin')
                user._state.adding = False  # ← ключевая строка!
                return user
        except UserApp.DoesNotExist:
            pass
        return None

    def get_user(self, user_id):
        try:
            user_app = UserApp.objects.get(id=user_id)
            user = User(username=user_app.username)
            user.id = user_app.id
            user.is_staff = True
            user.is_superuser = (user_app.role.name == 'admin')
            user._state.adding = False  # ← без этого будет ошибка
            return user
        except UserApp.DoesNotExist:
            return None