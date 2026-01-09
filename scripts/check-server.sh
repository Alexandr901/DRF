#!/bin/bash

echo "🔍 Проверка состояния сервера"

# Проверка Nginx
echo "1. Проверка Nginx..."
sudo systemctl status nginx --no-pager

# Проверка Gunicorn
echo -e "\n2. Проверка Gunicorn..."
sudo systemctl status gunicorn-ip --no-pager

# Проверка PostgreSQL
echo -e "\n3. Проверка PostgreSQL..."
sudo systemctl status postgresql --no-pager

# Проверка Redis
echo -e "\n4. Проверка Redis..."
sudo systemctl status redis-server --no-pager

# Проверка сетевых портов
echo -e "\n5. Проверка открытых портов..."
sudo netstat -tulpn | grep -E ':80|:5432|:6379|:8000'

# Проверка дискового пространства
echo -e "\n6. Проверка дискового пространства..."
df -h

# Проверка памяти
echo -e "\n7. Проверка использования памяти..."
free -h
