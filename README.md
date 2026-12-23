# Gira Sports

Sports news site: Django REST API (`backend/`) + React/Vite/Tailwind frontend (`frontend/`).
Design docs (ERD, C1/C2/component diagrams) are in `docs/`.

## Run it locally

**Quickest:** `bash quick_run.sh` sets everything up on the first run and starts both servers (`--reset` wipes the local database). Manual steps:

```bash
# 1. Backend  (http://127.0.0.1:8000)
cd backend
python -m venv venv && source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo          # categories, demo stories, chief editor: chief@gira.local / ChangeMe-123
python manage.py runserver

# 2. Frontend (http://localhost:5173) - in a second terminal
cd frontend
npm install
npm run dev                          # /api is proxied to Django
```

Change the seeded chief-editor password straight away (`python manage.py changepassword chief@gira.local`).
Django admin: http://127.0.0.1:8000/admin/

Tests: `cd backend && python manage.py test` · Lint/build: `cd frontend && npm run lint && npm run build`

## Theme

The frontend is built mobile-first: every screen was checked at 320, 360, 390, 768, 1024 and 1440px in both themes (no sideways scrolling, 44px touch targets, 16px form text so iOS doesn't zoom, contrast checked to WCAG AA). The nav collapses into a menu (with search) below 1024px, and the composer has Write/Preview tabs on small screens.

The colour palette lives in `frontend/src/styles/theme.css` (light and dark, switched by `<html data-theme>`). The header has a toggle; the choice is remembered and defaults to the OS setting.

## Roles

| Role | Can do |
|---|---|
| Viewer (default on sign-up) | Read, comment on articles, write community blog posts, start/reply to forum threads |
| Author | Also write articles: save drafts or submit for editing; edit/delete own |
| Editor | Also publish/archive articles, edit authors' articles, work the review queue |
| Chief editor | Everything, plus manage categories, user roles, and delete any comment/post |

Nobody can pick their own role at sign-up; the chief editor promotes users in **Dashboard → Users & roles**.

## API (`/api/v1/`, token auth: `Authorization: Token <key>`)

`auth/register|login|logout|me` · `articles/` (list, create) · `articles/<slug>/` · `articles/trending/` ·
`articles/mine/` · `articles/review/` · `articles/<slug>/view/` · `articles/<slug>/comments/` · `comments/<id>/` ·
`categories/` · `blog/` · `blog/<slug>/` · `forum/` · `forum/<id>/replies/` · `search/?q=` · `videos/` · `users/` · `users/<id>/role/`

## Configuration

See `backend/.env.example`. For production set `DJANGO_DEBUG=0`, a real `DJANGO_SECRET_KEY`, `DJANGO_ALLOWED_HOSTS`,
`CORS_ALLOWED_ORIGINS`, and build the frontend with `VITE_API_URL` pointing at the API (`frontend/.env.example`).

## Scores & fixtures (api-football.com)

Put `API_FOOTBALL_KEY` in `backend/.env`; choose leagues with `FIXTURE_LEAGUES` (default `39`).

- `python manage.py sync_fixtures` syncs once; `--loop` repeats every 6 hours (`quick_run.sh` starts this for you).
- In production, run the loop under a process manager, or use cron: `0 */6 * * * cd /path/to/backend && venv/bin/python manage.py sync_fixtures`
- `GET /api/v1/fixtures/?view=upcoming|results` reads the database only.
- `GET /api/v1/fixtures/<id>/lineups/` reads the database; if lineups are missing it calls the API once and saves them (empty answers are retried after 10 minutes, or 24 hours for finished matches).

## Before launch

- Open `frontend/src/siteConfig.js` and set `contactEmail` (shown on the Contact page and in the Privacy/Terms text) and `jurisdiction` (adds a governing-law line to the Terms). Update `legalUpdated` whenever you edit the legal text.
- The Privacy Policy and Terms are plain-language drafts written from what the app actually does; have a lawyer or your local data-protection rules check them before you rely on them.
