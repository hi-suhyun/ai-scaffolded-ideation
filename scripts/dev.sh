#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

cleanup() {
  trap - SIGTERM SIGINT
  kill 0
}

trap cleanup SIGTERM SIGINT

(
  cd "$ROOT_DIR/backend"
  if [ -d ".venv" ]; then
    source .venv/bin/activate
  fi
  uvicorn app.main:app --reload --port 8000
) &

(
  cd "$ROOT_DIR/frontend"
  npm run dev
) &

wait
