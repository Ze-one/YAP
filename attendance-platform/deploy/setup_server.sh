#!/usr/bin/env bash
set -euo pipefail
APP_USER=attendance
APP_ROOT=/opt/attendance
WEB_ROOT=/var/www/attendance
DB_NAME=attendance
DB_USER=attendance
DOMAIN=${DOMAIN:-attendance.example.edu}
export DEBIAN_FRONTEND=noninteractive
apt-get update
apt-get install -y python3.11 python3.11-venv python3-pip postgresql postgresql-contrib nginx nodejs npm rsync
id -u "$APP_USER" >/dev/null 2>&1 || useradd --system --home "$APP_ROOT" --shell /usr/sbin/nologin "$APP_USER"
mkdir -p "$APP_ROOT" "$WEB_ROOT" /etc/attendance /var/log/attendance
rsync -a backend/ "$APP_ROOT/backend/"
python3.11 -m venv "$APP_ROOT/venv"
"$APP_ROOT/venv/bin/pip" install --upgrade pip wheel
"$APP_ROOT/venv/bin/pip" install -r "$APP_ROOT/backend/requirements.txt"
sudo -u postgres psql <<SQL
DO \$\$ BEGIN
  CREATE ROLE $DB_USER LOGIN PASSWORD 'attendance';
EXCEPTION WHEN duplicate_object THEN NULL;
END \$\$;
SELECT 'CREATE DATABASE $DB_NAME OWNER $DB_USER' WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = '$DB_NAME')\gexec
SQL
if [ ! -f /etc/attendance/attendance.env ]; then
  SECRET=$(openssl rand -hex 32)
  cat >/etc/attendance/attendance.env <<ENV
ATTENDANCE_DATABASE_URL=postgresql+asyncpg://$DB_USER:attendance@127.0.0.1:5432/$DB_NAME
ATTENDANCE_SECRET_KEY=$SECRET
ATTENDANCE_ALLOWED_CIDRS=10.10.0.0/16,127.0.0.1/32,::1/128
ATTENDANCE_CORS_ORIGINS=https://$DOMAIN
ENV
fi
(cd frontend && npm ci && npm run build)
rsync -a frontend/dist/ "$WEB_ROOT/dist/"
cp deploy/attendance-backend.service /etc/systemd/system/attendance-backend.service
sed "s/attendance.example.edu/$DOMAIN/g" deploy/nginx.conf >/etc/nginx/sites-available/attendance
ln -sfn /etc/nginx/sites-available/attendance /etc/nginx/sites-enabled/attendance
chown -R "$APP_USER":www-data "$APP_ROOT" /var/log/attendance
chown -R www-data:www-data "$WEB_ROOT"
systemctl daemon-reload
systemctl enable --now attendance-backend
nginx -t
systemctl reload nginx
