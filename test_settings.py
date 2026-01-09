"""
Настройки для тестирования в CI/CD.
"""

import os
from lms_project.settings import *

# Переопределяем настройки для тестов
SECRET_KEY = os.getenv(
    'SECRET_KEY',
    'django-insecure-test-key-1234567890abcdefghijklmnopqrstuvwxyz'
)

DEBUG = True

ALLOWED_HOSTS = ['localhost', '127.0.0.1', 'testserver']

# База данных для тестов
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.getenv('POSTGRES_DB', 'test_lms'),
        'USER': os.getenv('POSTGRES_USER', 'test_user'),
        'PASSWORD': os.getenv('POSTGRES_PASSWORD', 'test_pass'),
        'HOST': os.getenv('POSTGRES_HOST', 'localhost'),
        'PORT': os.getenv('POSTGRES_PORT', '5432'),
        'TEST': {
            'NAME': 'test_lms_db',
        },
    }
}

# Отключаем кеширование для тестов
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.dummy.DummyCache',
    }
}

# Отключаем отправку email
EMAIL_BACKEND = 'django.core.mail.backends.locmem.EmailBackend'

# Ускоряем тесты паролей
PASSWORD_HASHERS = [
    'django.contrib.auth.hashers.MD5PasswordHasher',
]

# Отключаем мидлваре которые мешают тестам
MIDDLEWARE = [
    middleware for middleware in MIDDLEWARE
    if 'SecurityMiddleware' not in middleware
]

# Настройки для тестов
TEST_RUNNER = 'django.test.runner.DiscoverRunner'
