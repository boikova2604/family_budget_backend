#!/bin/sh
set -e

echo "Running database migrations..."
python src/scripts/migrate.py upgrade head

echo "Starting application..."
exec "$@"
