#!/bin/bash

# Скрипт для установки Django приложения на чистый сервер по IP

SERVER_IP=$(hostname -I | awk '{print $1}')
echo "🚀 Установка на сервер с IP: $SERVER_IP"

# 1. Обновление системы
echo "1. Обновление системы..."
sudo apt update && sudo apt upgrade -y

# 2. Установка базовых пакетов
echo "2. Установка базовых пакетов..."
sudo apt install -y \
    python3.11 \
    python3.11-venv \
    python3-pip \
    postgresql \
    postgresql-contrib \
    nginx \
    git \
    curl \
    htop \
    ufw

# 3. Настройка брандмауэра
echo "3. Настройка брандмауэра..."
sudo ufw allow 22/tcp
sudo ufw allow 80/tcp
sudo ufw --force enable

# 4. Настройка базы данных
echo "4. Настройка PostgreSQL..."
sudo -u postgres psql -c "CREATE DATABASE lms_db;"
sudo -u postgres psql -c "CREATE USER lms_user WITH PASSWORD 'secure_password_123';"
sudo -u postgres psql -c "GRANT ALL PRIVILEGES ON DATABASE lms_db TO lms_user;"

# 5. Создание пользователя и директорий
echo "5. Создание пользователя..."
sudo useradd -m -s /bin/bash django || true
sudo mkdir -p /var/www/lms
sudo chown -R django:django /var/www/lms

# 6. Настройка Nginx
echo "6. Настройка Nginx..."
sudo tee /etc/nginx/sites-available/lms-ip > /dev/null <<EOF
server {
    listen 80;
    server_name $SERVER_IP;

    location /static/ {
        alias /var/www/lms/staticfiles/;
    }

    location /media/ {
        alias /var/www/lms/media/;
    }

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
    }
}
EOF

sudo ln -sf /etc/nginx/sites-available/lms-ip /etc/nginx/sites-enabled/
sudo rm -f /etc/nginx/sites-enabled/default
sudo nginx -t
sudo systemctl restart nginx

# 7. Настройка systemd службы
echo "7. Настройка systemd службы..."
sudo tee /etc/systemd/system/gunicorn-ip.service > /dev/null <<EOF
[Unit]
Description=Gunicorn for LMS
After=network.target

[Service]
User=django
Group=django
WorkingDirectory=/var/www/lms
Environment="PATH=/var/www/lms/venv/bin"
ExecStart=/var/www/lms/venv/bin/gunicorn \\
          --workers 3 \\
          --bind 127.0.0.1:8000 \\
          lms_project.wsgi:application
Restart=always

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl daemon-reload
sudo systemctl enable gunicorn-ip

echo "✅ Установка завершена!"
echo "🌐 Приложение будет доступно по адресу: http://$SERVER_IP/"
echo "📋 Следующие шаги:"
echo "   1. Скопируйте код в /var/www/lms"
echo "   2. Настройте .env файл"
echo "   3. Запустите: sudo systemctl start gunicorn-ip"
