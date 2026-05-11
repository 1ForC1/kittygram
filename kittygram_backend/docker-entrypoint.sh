#!/bin/sh
set -e

python manage.py migrate --noinput

if [ -n "$DJANGO_SUPERUSER_USERNAME" ] && [ -n "$DJANGO_SUPERUSER_EMAIL" ]; then
  python manage.py createsuperuser --noinput 2>/dev/null || true
fi

exec gunicorn --bind 0.0.0.0:8000 --access-logfile - --error-logfile - kittygram_backend.wsgi
