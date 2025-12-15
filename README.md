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
