#!/bin/sh
set -eu

python manage.py migrate --noinput
python manage.py inisialisasi_cms
python manage.py collectstatic --noinput

exec gunicorn --bind "0.0.0.0:${PORT:-8000}" \
    --workers "${GUNICORN_WORKERS:-2}" \
    --access-logfile - --error-logfile - config.wsgi:application
