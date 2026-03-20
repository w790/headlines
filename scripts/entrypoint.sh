#!/bin/bash
set -e

# Ожидаем готовности базы данных (опционально, но полезно)
echo "Waiting for database..."
# Здесь можно добавить проверку доступности порта 5432, 
# если контейнер падает слишком быстро при первом запуске.

# Запускаем миграции
echo "Running migrations..."
alembic upgrade head

# Запускаем основное приложение
echo "Starting application..."
exec "$@"
