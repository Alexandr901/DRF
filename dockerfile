# Базовый образ Python
FROM python:3.11-slim-bullseye

# Устанавливаем системные зависимости
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    postgresql-client \
    curl \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Устанавливаем рабочую директорию
WORKDIR /app

# Сначала копируем только requirements.txt для кэширования
COPY requirements.txt .

# Устанавливаем Python зависимости
RUN pip install --upgrade pip && \
    pip install -r requirements.txt --no-cache-dir

# Копируем остальные файлы проекта
COPY . .

# Создаем необходимые директории
RUN mkdir -p staticfiles media

# Создаем пользователя для безопасности
RUN adduser --disabled-password --gecos '' django && \
    chown -R django:django /app

# Переключаемся на непривилегированного пользователя
USER django

# Открываем порт
EXPOSE 8000
