import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'solovki_marketplace.settings')
django.setup()

from django.contrib import admin
from users.models import CustomUser

print("=== ПРОВЕРКА АДМИНКИ ===")

# Проверим зарегистрированные модели
print("1. Зарегистрированные модели:")
for model, admin_class in admin.site._registry.items():
    print(f"   - {model._meta.app_label}.{model._meta.model_name} -> {admin_class.__class__.__name__}")

# Проверим конкретно пользователей
print("\n2. Модель пользователя:")
print(f"   - Модель: {CustomUser}")
print(f"   - Зарегистрирована: {CustomUser in admin.site._registry}")

if CustomUser in admin.site._registry:
    admin_class = admin.site._registry[CustomUser]
    print(f"   - Класс админки: {admin_class.__class__.__name__}")
    print(f"   - list_display: {getattr(admin_class, 'list_display', 'НЕТ')}")

print("\n3. Проверка миграций:")
from django.db import connection
with connection.cursor() as cursor:
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()
    user_tables = [t[0] for t in tables if 'user' in t[0].lower()]
    print(f"   - Таблицы пользователей: {user_tables}")

print("\n4. Проверка настроек:")
from django.conf import settings
print(f"   - AUTH_USER_MODEL: {getattr(settings, 'AUTH_USER_MODEL', 'НЕ НАЙДЕН')}")
print(f"   - INSTALLED_APPS: users в списке = {'users' in getattr(settings, 'INSTALLED_APPS', [])}")