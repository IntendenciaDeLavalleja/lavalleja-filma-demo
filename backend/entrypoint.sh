#!/bin/sh
set -eu

: "${SECRET_KEY:?Configurá SECRET_KEY}"
: "${FRONTEND_URL:?Configurá SITE_URL}"

flask --app app:create_app init-db
flask --app app:create_app seed-filma --if-empty

exec gunicorn -c /app/gunicorn.conf.py 'app:create_app()'
