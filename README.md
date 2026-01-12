# DRF

## 🚀 Быстрый старт с Docker

### 1. Клонирование репозитория
```bash
  https://github.com/Alexandr901/DRF
```
```bash
  cd DRF
```
### 2. Настройка переменных окружения

#### Копируем шаблон переменных окружения
```bash
  cp .env.env
```
#### Редактируем .env файл (укажите свои значения)
nano .env

### 3. Запуск проекта

#### Запуск всех сервисов
```bash
  docker-compose up -d
```
#### Запуск только определенных сервисов
```bash
  docker-compose up -d backend db redis
```
#### Запуск в режиме разработки
```bash
  docker-compose -f docker-compose.yml -f docker-compose.override.yml up -d
```
### 4. Проверка работоспособности

#### Проверка статуса контейнеров
```bash
  docker-compose ps
```
#### Просмотр логов бэкенда
```bash
  docker-compose logs -f backend
```
#### Проверка API
curl http://localhost:8000/api/

#### Проверка базы данных
docker-compose exec db psql -U lms_user -d lms_db -c "SELECT version();"

#### Проверка Redis
docker-compose exec redis redis-cli ping

### 5. Остановка проекта

#### Остановка с сохранением данных
```bash
  docker-compose down
```
#### Остановка с удалением данных
```bash
  docker-compose down -v
```

# 🚀 Деплой на продакшн сервер

## Настройка удаленного сервера (VPS)

### Требования к серверу
- Ubuntu 22.04 LTS или выше
- Минимум 1GB RAM, 20GB HDD
- Python 3.11+
- PostgreSQL 15+
- Nginx

### Быстрая настройка сервера

# Подключение к серверу
ssh root@89.104.74.154

# 1. Обновление системы и установка базовых пакетов
sudo apt update && sudo apt upgrade -y

sudo apt install -y python3.11 python3.11-venv python3-pip postgresql nginx git curl

# 2. Настройка базы данных PostgreSQL
sudo -u postgres psql -c "CREATE DATABASE lms_db;"

sudo -u postgres psql -c "CREATE USER lms_user WITH PASSWORD 'lms_password';"

sudo -u postgres psql -c "GRANT ALL PRIVILEGES ON DATABASE lms_db TO lms_user;"

# 3. Создание пользователя для приложения
sudo useradd -m -s /bin/bash django

sudo mkdir -p /var/www/lms

sudo chown -R django:django /var/www/lms

sudo chmod -R 755 /var/www/lms

# 4. Настройка брандмауэра
sudo ufw allow 22/tcp    # SSH

sudo ufw allow 80/tcp    # HTTP

sudo ufw allow 443/tcp   # HTTPS (опционально)

sudo ufw --force enable

# 5. Настройка systemd службы для Gunicorn
sudo tee /etc/systemd/system/gunicorn.service > /dev/null << 'EOF'
[Unit]

Description=gunicorn daemon

After=network.target

[Service]
User=django

Group=django

WorkingDirectory=/var/www/lms

Environment="PATH=/var/www/lms/venv/bin"

ExecStart=/var/www/lms/venv/bin/gunicorn \

          --workers 3 \

          --bind 127.0.0.1:8000 \

          lms_project.wsgi:application

Restart=always

[Install]

WantedBy=multi-user.target

EOF

sudo systemctl daemon-reload

sudo systemctl enable gunicorn

# 6. Настройка Nginx
sudo tee /etc/nginx/sites-available/lms > /dev/null << 'EOF'

server {

    listen 80;

    server_name _;
    
    location /static/ {
        alias /var/www/lms/staticfiles/;

        expires 30d;
    }
    
    location /media/ {
        alias /var/www/lms/media/;
        expires 30d;
    }
    
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
EOF

sudo ln -sf /etc/nginx/sites-available/lms /etc/nginx/sites-enabled/

sudo rm -f /etc/nginx/sites-enabled/default

sudo nginx -t

sudo systemctl restart nginx

## Запуск автоматического деплоя
Приложение автоматически деплоится при каждом пуше в ветку main:

### Локально на вашем компьютере
git add .

git commit -m "Обновление приложения"

git push origin main

После пуша:

GitHub Actions запустит тесты

Если тесты пройдут успешно, начнется деплой

Приложение будет доступно по адресу: http://89.104.74.154/

## Ручной запуск workflow
Если нужно запустить деплой вручную:

Перейдите на GitHub → Actions

Выберите workflow "Django CI/CD Pipeline"

Нажмите "Run workflow"

Выберите ветку main
