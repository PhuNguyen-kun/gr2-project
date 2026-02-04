#!/usr/bin/env bash
set -euo pipefail

# Laravel container entrypoint
# - Ensures .env exists (for local docker usage)
# - Ensures APP_KEY is set
# - Creates storage symlink (optional)
# - Runs migrations (optional, controlled via env)

cd /var/www/html

# Ensure writable directories are writable even with bind mounts.
# We run entrypoint as root and let php-fpm manage workers as www-data.
mkdir -p storage/framework/{cache,sessions,views} bootstrap/cache
chown -R www-data:www-data storage bootstrap/cache || true
chmod -R ug+rwX storage bootstrap/cache || true

if [ ! -f ".env" ] && [ -f ".env.example" ]; then
  cp .env.example .env
fi

# Generate app key if missing.
if php -r "exit(empty(env('APP_KEY')) ? 0 : 1);" >/dev/null 2>&1; then
  php artisan key:generate --ansi || true
fi

# Optionally run migrations on startup.
if [ "${RUN_MIGRATIONS:-false}" = "true" ]; then
  php artisan migrate --force --ansi || true
fi

exec "$@"

