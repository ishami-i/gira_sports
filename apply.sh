#!/usr/bin/env bash
# apply.sh - apply the finalized Gira Sports changes onto your existing repo.
#
# Usage (run from the root of your gira_sports repo, the folder that has backend/ and frontend/):
#   bash apply.sh [path/to/gira_sports_final.zip] [--setup]
#
# - Default zip location: next to this script.
# - Your .git folder is never touched, except: untracking build/db junk and removing a
#   GitHub token from the remote URL if one is embedded there (nothing is committed).
# - --setup also installs dependencies, migrates, seeds demo data, and runs the checks.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ZIP=""; SETUP=0
for arg in "$@"; do
  case "$arg" in
    --setup) SETUP=1 ;;
    *) ZIP="$arg" ;;
  esac
done
ZIP="${ZIP:-$SCRIPT_DIR/gira_sports_final.zip}"

[ -f backend/manage.py ] && [ -f frontend/package.json ] || {
  echo "Run this from the root of your gira_sports repo (the folder containing backend/ and frontend/)." >&2; exit 1; }
[ -f "$ZIP" ] || { echo "Cannot find $ZIP - put gira_sports_final.zip next to apply.sh or pass its path." >&2; exit 1; }
command -v unzip >/dev/null || { echo "unzip is required." >&2; exit 1; }

# 1. Backup what will change
STAMP="$(date +%Y%m%d-%H%M%S)"
BACKUP=".apply-backup-$STAMP.tar.gz"
tar -czf "$BACKUP" --exclude='*/node_modules' --exclude='*/__pycache__' backend frontend/src frontend/index.html \
  frontend/vite.config.js .gitignore docs 2>/dev/null || true
echo "[1/6] Backup saved: $BACKUP"

# 2. Set aside the OLD-schema SQLite DB only (its tables no longer match the new models).
#    A database that already has the new schema is kept, so re-running this script is safe.
if [ -f backend/db.sqlite3 ]; then
  if python3 - <<'PYEOF'
import sqlite3, sys
try:
    con = sqlite3.connect("backend/db.sqlite3")
    new = con.execute("select 1 from sqlite_master where name='news_app_article'").fetchone()
    sys.exit(0 if new else 1)
except Exception:
    sys.exit(1)
PYEOF
  then
    echo "[2/6] Existing database already uses the new schema - kept"
  else
    mv backend/db.sqlite3 "backend/db.sqlite3.old-$STAMP"
    echo "[2/6] Old database moved to backend/db.sqlite3.old-$STAMP"
  fi
else
  echo "[2/6] No old database found"
fi

# 3. Remove files the new version replaces or no longer uses
OBSOLETE=(
  backend/set_up.sh
  backend/news_app/api/v1/live_urls.py
  backend/news_app/api/v1/player_urls.py
  backend/news_app/api/v1/fixture_urls.py
  backend/news_app/api/v1/views_count_url.py
  backend/news_app/views/live_views.py
  backend/news_app/views/player_views.py
  backend/news_app/views/fixture_views.py
  backend/news_app/views/team_views.py
  backend/news_app/views/views_count.py
  backend/news_app/services/comment_service.py
  backend/news_app/services/blog_post_service.py
  backend/news_app/services/forum_service.py
  backend/news_app/services/forum_comment_service.py
  backend/news_app/permissions/is_admin.py
  backend/news_app/permissions/is_chief.py
  backend/news_app/permissions/is_author.py
  backend/news_app/permissions/is_editor.py
  backend/news_app/permissions/is_viewer.py
  backend/news_app/utils/constants.py
  backend/news_app/utils/helpers.py
  backend/news_app/utils/validators.py
  backend/news_app/tasks/__init__.py
  backend/news_app/tasks/fetch_live_scores.py
  backend/news_app/tasks/fetch_youtube_videos.py
  backend/news_app/tasks/send_notifications.py
  backend/news_app/tasks/update_trending.py
)
for f in "${OBSOLETE[@]}"; do rm -f "$f"; done
find backend -name __pycache__ -type d -prune -exec rm -rf {} + 2>/dev/null || true
rmdir backend/news_app/tasks 2>/dev/null || true
echo "[3/6] Removed ${#OBSOLETE[@]} obsolete files"

# 4. Copy the new project files over the old ones (.git and node_modules are not in the zip)
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
unzip -q "$ZIP" -d "$TMP"
SRC="$TMP/gira_sports"
[ -d "$SRC/backend" ] || { echo "Unexpected zip layout." >&2; exit 1; }
cp -R "$SRC"/. ./
echo "[4/6] Project files updated"

# 5. Git hygiene (stages removals only; commits nothing)
if [ -d .git ] && command -v git >/dev/null; then
  git rm -r -q --cached --ignore-unmatch frontend/dist backend/db.sqlite3 >/dev/null 2>&1 || true
  git ls-files -z '*__pycache__*' 2>/dev/null | xargs -0 -r git rm -q --cached >/dev/null 2>&1 || true
  URL="$(git remote get-url origin 2>/dev/null || true)"
  if [[ "$URL" =~ ^https://[^@/]+@github\.com/(.+)$ ]]; then
    git remote set-url origin "https://github.com/${BASH_REMATCH[1]}"
    echo "[5/6] Removed a credential from the 'origin' URL. REVOKE that GitHub token in GitHub > Settings > Developer settings."
  else
    echo "[5/6] Git remote looks clean"
  fi
else
  echo "[5/6] No git repo here, skipped"
fi

# 6. Optional setup + verification
if [ "$SETUP" = 1 ]; then
  echo "[6/6] Setting up..."
  ( cd backend
    python3 -m venv venv
    . venv/bin/activate
    pip install -q -r requirements.txt
    python manage.py migrate -v0
    python manage.py seed_demo
    python manage.py test
  )
  ( cd frontend && npm install --no-audit --no-fund && npm run lint && npm run build )
  echo "Done. Start everything with:  bash quick_run.sh"
else
  cat <<'MSG'
[6/6] Files applied. Next steps:

  bash quick_run.sh          # installs everything on first run and starts both servers
                             # then open http://localhost:5173  (chief@gira.local / ChangeMe-123)

(or re-run:  bash apply.sh --setup   to also run the tests, lint and build)
MSG
fi
echo "Review with 'git status' / 'git diff' before committing. Backup: $BACKUP"
