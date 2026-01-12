"""
Скрипт для настройки тестового окружения.
"""

import os
import sys

# Устанавливаем переменные окружения для тестов
os.environ.setdefault('SECRET_KEY', 'django-insecure-test-key-1234567890')
os.environ.setdefault('DEBUG', 'True')
os.environ.setdefault('ALLOWED_HOSTS', 'localhost,127.0.0.1,testserver')
os.environ.setdefault('POSTGRES_DB', 'test_lms')
os.environ.setdefault('POSTGRES_USER', 'test_user')
os.environ.setdefault('POSTGRES_PASSWORD', 'test_pass')
os.environ.setdefault('POSTGRES_HOST', 'localhost')
os.environ.setdefault('POSTGRES_PORT', '5432')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')

print("✅ Test environment variables set")
