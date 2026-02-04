FROM php:8.3-fpm-bookworm

# Install system dependencies and PHP extensions required by Laravel.
# Keep this list minimal for faster builds.
RUN apt-get update \
  && apt-get install -y --no-install-recommends \
    git \
    unzip \
    libzip-dev \
    libicu-dev \
    libpq-dev \
    curl \
  && docker-php-ext-install -j"$(nproc)" \
    pdo \
    pdo_mysql \
    intl \
    zip \
  && rm -rf /var/lib/apt/lists/*

# Install Composer (official image).
COPY --from=composer:2 /usr/bin/composer /usr/bin/composer

WORKDIR /var/www/html

# Copy application code.
COPY . /var/www/html

# Install PHP dependencies.
RUN composer install --no-interaction --prefer-dist --optimize-autoloader

# Ensure correct permissions for Laravel writable directories.
RUN chown -R www-data:www-data /var/www/html/storage /var/www/html/bootstrap/cache

COPY docker/entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

EXPOSE 9000

ENTRYPOINT ["/entrypoint.sh"]
CMD ["php-fpm"]

