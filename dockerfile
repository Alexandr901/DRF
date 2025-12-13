# Базовый образ Python 3.13
FROM python:3.13-slim-bullseye

# Устанавливаем системные зависимости
RUN apt-get update && apt-get install -y \
    gcc \
    postgresql-client \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Устанавливаем Poetry
RUN pip install poetry

# Устанавливаем рабочую директорию
WORKDIR /app

# Копируем файл зависимостей (без poetry.lock)
COPY pyproject.toml ./

# Устанавливаем зависимости Python
RUN poetry config virtualenvs.create false \
    && poetry install --no-root

# Копируем остальные файлы проекта
COPY . .

# Создаем пользователя для безопасности
RUN useradd -m -u 1000 django \
    && chown -R django:django /app

# Переключаемся на непривилегированного пользователя
USER django

# Открываем порт
EXPOSE 8000
