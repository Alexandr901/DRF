#!/bin/bash

# Конфигурация
SERVER_IP="89.104.74.154"
SERVER_USER="django"
PROJECT_PATH="/var/www/lms"
BRANCH="main"

echo "🚀 Начинаем деплой на сервер $SERVER_IP"

# Копируем файлы
echo "📦 Копируем файлы на сервер..."
rsync -avz \
  --exclude '.git' \
  --exclude '.github' \
  --exclude 'venv' \
  --exclude '__pycache__' \
  --exclude '*.pyc' \
  --exclude '.env' \
  ./ $SERVER_USER@$SERVER_IP:$PROJECT_PATH/

# Выполняем команды на сервере
echo "⚙️  Выполняем деплой на сервере..."
ssh $SERVER_USER@$SERVER_IP "
  cd $PROJECT_PATH

  # Обновляем код из git
  git fetch origin
  git checkout $BRANCH
  git pull origin $BRANCH

  # Обновляем зависимости
  source venv/bin/activate
  pip install --upgrade pip
  pip install -r requirements.txt

  # Применяем миграции
  python manage.py migrate --noinput

  # Собираем статические файлы
  python manage.py collectstatic --noinput

  # Перезапускаем службы
  sudo systemctl restart gunicorn
  sudo systemctl reload nginx

  echo '✅ Деплой завершен!'
  echo '🌐 Приложение доступно по адресу: http://$SERVER_IP/'
"
