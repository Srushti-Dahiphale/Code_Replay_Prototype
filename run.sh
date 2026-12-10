#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

echo "[run.sh] Starting ScamSaathi MVP..."

# Backend
if [ ! -d "$ROOT_DIR/.venv" ]; then
  echo "[run.sh] Creating Python venv..."
  python3 -m venv "$ROOT_DIR/.venv"
fi
source "$ROOT_DIR/.venv/bin/activate"
pip install --upgrade pip >/dev/null
pip install -r "$ROOT_DIR/backend/requirements.txt"

export PYTHONPATH="$ROOT_DIR/backend"
export DATABASE_URL="${DATABASE_URL:-sqlite:///./scamsaathi.db}"
export APP_ENV="${APP_ENV:-dev}"
export LLM_API_KEY="${LLM_API_KEY:-}"
export LLM_BASE_URL="${LLM_BASE_URL:-}"
export LLM_MODEL="${LLM_MODEL:-}"

echo "[run.sh] Seeding DB if needed..."
python -c "from app.seed import seed; seed()" || true

echo "[run.sh] Starting API on http://localhost:8000 ..."
uvicorn app.main:app --app-dir "$ROOT_DIR/backend" --host 0.0.0.0 --port 8000 &
API_PID=$!

# Frontend
if [ ! -d "$ROOT_DIR/frontend/node_modules" ]; then
  echo "[run.sh] Installing frontend deps..."
  (cd "$ROOT_DIR/frontend" && npm install)
fi
echo "[run.sh] Starting PWA on http://localhost:5173 ..."
(cd "$ROOT_DIR/frontend" && npm run dev) &
WEB_PID=$!

cleanup() {
  echo "[run.sh] Shutting down..."
  kill "$API_PID" 2>/dev/null || true
  kill "$WEB_PID" 2>/dev/null || true
}
trap cleanup EXIT INT TERM

wait