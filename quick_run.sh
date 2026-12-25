#!/usr/bin/env bash
# quick_run.sh - set up (first run only) and start Gira Sports: Django API + React frontend.
#
#   bash quick_run.sh            start both servers
#   bash quick_run.sh --reset    wipe the local database first, then re-seed demo data
#
# Backend  -> http://127.0.0.1:8000   (API + /admin/)
# Frontend -> http://localhost:5173   (open this one)
# Demo chief editor (created on first run): chief@gira.local / ChangeMe-123
# Press Ctrl+C to stop both servers.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND="$ROOT/backend"; FRONTEND="$ROOT/frontend"
RESET=0; [ "${1:-}" = "--reset" ] && RESET=1

need() { command -v "$1" >/dev/null 2>&1 || { echo "Missing '$1'. Please install it first." >&2; exit 1; }; }
PY=python3; command -v python3 >/dev/null 2>&1 || PY=python
need "$PY"; need node; need npm
[ -f "$BACKEND/manage.py" ] && [ -f "$FRONTEND/package.json" ] || { echo "Run this from the gira_sports repo root." >&2; exit 1; }

port_busy() { "$PY" - "$1" <<'PYEOF'
import socket, sys
s = socket.socket(); s.settimeout(0.5)
sys.exit(0 if s.connect_ex(("127.0.0.1", int(sys.argv[1]))) == 0 else 1)
PYEOF
}
for p in 8000 5173; do
  if port_busy "$p"; then echo "Port $p is already in use - stop whatever is using it and try again." >&2; exit 1; fi
done

# ---- Backend setup ----
cd "$BACKEND"
[ -d venv ] || { echo "==> Creating Python virtualenv"; "$PY" -m venv venv; }
# shellcheck disable=SC1091
if [ -f venv/bin/activate ]; then . venv/bin/activate; else . venv/Scripts/activate; fi

REQ_STAMP="venv/.requirements.sha"
REQ_NOW="$(cksum < requirements.txt)"
if [ ! -f "$REQ_STAMP" ] || [ "$(cat "$REQ_STAMP")" != "$REQ_NOW" ]; then
  echo "==> Installing backend dependencies"
  pip install -q -r requirements.txt
  echo "$REQ_NOW" > "$REQ_STAMP"
fi

[ "$RESET" = 1 ] && { echo "==> Resetting database"; rm -f db.sqlite3; }
FIRST_RUN=0; [ -f db.sqlite3 ] || FIRST_RUN=1
echo "==> Checking backend apps"
python manage.py check
# Without a migration file, "migrate" silently skips an app's tables (this hid the fixture app)
python manage.py makemigrations --check --dry-run || {
  echo "Some models have no migration. Run: cd backend && venv/bin/python manage.py makemigrations news_app fixture" >&2; exit 1; }
echo "==> Applying migrations"
python manage.py migrate -v0
[ "$FIRST_RUN" = 1 ] && { echo "==> Seeding demo data"; python manage.py seed_demo; }

# ---- Frontend setup ----
cd "$FRONTEND"
if [ ! -d node_modules ] || [ package-lock.json -nt node_modules ]; then
  echo "==> Installing frontend dependencies"
  npm install --no-audit --no-fund
  touch node_modules
fi

# ---- Start both, stop both together ----
PIDS=()
cleanup() {
  trap - INT TERM EXIT
  echo; echo "==> Stopping servers"
  for pid in "${PIDS[@]:-}"; do [ -n "$pid" ] && kill "$pid" 2>/dev/null || true; done
  wait 2>/dev/null || true
}
trap cleanup INT TERM EXIT

( cd "$BACKEND" && exec python manage.py runserver 127.0.0.1:8000 ) & PIDS+=($!)
( cd "$FRONTEND" && exec npm run dev -- --port 5173 --strictPort ) & PIDS+=($!)
# Fixtures/scores: sync now if stale, then every 6 hours
if grep -Eq '^API_FOOTBALL_KEY=.+' "$BACKEND/.env" 2>/dev/null || [ -n "${API_FOOTBALL_KEY:-}" ]; then
  ( cd "$BACKEND" && PYTHONUNBUFFERED=1 exec python manage.py sync_fixtures --loop ) & PIDS+=($!)
else
  echo "==> No API_FOOTBALL_KEY in backend/.env - fixtures and scores will not sync."
fi

echo
echo "  Gira Sports is starting:  http://localhost:5173   (API: http://127.0.0.1:8000)"
echo "  Sign in as chief@gira.local / ChangeMe-123 (if you haven't changed it). Ctrl+C to stop."
echo

# exit as soon as either server dies
while kill -0 "${PIDS[0]}" 2>/dev/null && kill -0 "${PIDS[1]}" 2>/dev/null; do sleep 1; done
echo "A server stopped unexpectedly - shutting down."