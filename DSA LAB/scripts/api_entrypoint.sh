#!/usr/bin/env sh
# API entrypoint: migrate then start uvicorn
set -e
cd /app
export PYTHONPATH="/app/packages:/app/apps:${PYTHONPATH:-}"

echo "[entrypoint] running alembic upgrade head"
alembic -c packages/aiguard_infrastructure/persistence/alembic.ini upgrade head

echo "[entrypoint] starting uvicorn"
exec uvicorn api.main:app --host 0.0.0.0 --port 8000
