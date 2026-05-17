#!/usr/bin/env bash
set -euo pipefail

APP_DIR="${1:-$HOME/.ilta-demo}"
PORT="${ILTA_PORT:-5016}"

cd "$APP_DIR"

if [ ! -d ".venv" ]; then
  python3 -m venv .venv
fi

. .venv/bin/activate
pip install -r requirements.txt

if [ ! -f ".env" ]; then
  cp .env.example .env
fi

mkdir -p instance logs
nohup .venv/bin/gunicorn -w 2 -b "127.0.0.1:${PORT}" app:app > logs/ilta.log 2>&1 &
echo "ILTA started on 127.0.0.1:${PORT}"
