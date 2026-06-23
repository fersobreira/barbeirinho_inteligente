#!/bin/sh
set -e

mkdir -p /app/media /app/staticfiles

python manage.py migrate --noinput
python manage.py collectstatic --noinput

if [ "${SEED_DATA:-false}" = "true" ]; then
  python manage.py seed_data
fi

exec gunicorn config.wsgi:application --bind 0.0.0.0:8000 --workers "${GUNICORN_WORKERS:-3}" --timeout "${GUNICORN_TIMEOUT:-120}"
