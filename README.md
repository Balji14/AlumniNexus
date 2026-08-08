# AlumniNexus

A Django platform connecting students and alumni through job referrals, a
shared resource bank, mock interview booking, podcasts, and real-time chat —
with separate dashboards and permissions per role (Student / Alumni / Admin).

## Stack

- Django 5.2, PostgreSQL, Django Channels + Redis (real-time chat over
  WebSockets), server-rendered templates (Bootstrap 5 via CDN, no Node build
  step), WhiteNoise (static files), django-storages/boto3 (optional S3 media
  storage).

## Local development

**Option A — Run natively, zero infra (recommended for local dev):**

```bash
python -m venv .venv
.venv/Scripts/activate        # .venv\Scripts\Activate.ps1 on PowerShell
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py runserver
```

No Postgres, Redis, or Docker required — `.env` defaults `DATABASE_URL` to a
local SQLite file, and `config/settings/dev.py` points chat at Django
Channels' in-process layer instead of Redis. Both are single-process only
(fine for `runserver`, not for anything beyond it).

**Option B — Docker (matches production topology: Postgres + Redis + Daphne):**

```bash
docker compose up --build
```

Starts Postgres, Redis, and the web app together (migrations and
`collectstatic` run automatically on container start). Requires Docker
Desktop actually running first. Visit http://localhost:8000.

### Demo data

```bash
python manage.py seed_demo_data
```

Creates one Student, one Alumni, and one Admin account (all passwords
`DemoPass123!`), plus a sample referral, resource, interview slot, podcast,
company review, success story, and interview experience — enough to walk
every role's flow without registering by hand.

### Running tests

```bash
python manage.py test
```

40 tests cover model behavior, role-based permission enforcement (every
alumni-only/admin-only view is asserted to 403 the wrong role), the referral
verification workflow, interview booking, and the chat consumer (including
WebSocket auth and cross-conversation isolation) via Channels' test utilities
— no live Redis required for the suite itself.

## Deploying to production

1. Set real environment variables (see `.env.example`): `SECRET_KEY`,
   `ALLOWED_HOSTS`, `DATABASE_URL`, `REDIS_URL`, and, if using S3 for
   uploads, `USE_S3=True` plus the `AWS_*` variables.
2. Set `DJANGO_SETTINGS_MODULE=config.settings.production`.
3. Because chat runs over WebSockets, the app must be served by an **ASGI**
   server end-to-end — `daphne` (already in `requirements.txt`), not a
   WSGI-only server like plain gunicorn without an ASGI worker.
4. `python manage.py migrate && python manage.py collectstatic --noinput`
   (the Docker entrypoint and the `Procfile` `release` step both do this for
   you already).
5. Create your first real admin account with
   `python manage.py createsuperuser` — in-product "Admin" accounts are
   otherwise only created by promoting an existing user from another admin's
   dashboard (`/management/users/`), never via self-registration.

## Project layout

```
config/            settings (base/dev/production split), root urls, asgi/wsgi
accounts/          custom User model, auth, profile, role-based access helpers
core/              landing page, /dashboard/ role dispatcher, base template, error pages
resources/         Resource Bank
referrals/         Job Referrals (+ admin verification workflow)
chat/              Alumni Chat (Django Channels)
interviews/        Mock interview slot booking
podcasts/          Alumni podcasts
insights/          Company reviews, success stories, interview experiences
adminpanel/        Admin-role dashboard (users, moderation, analytics) at /management/
```

Each app follows standard Django structure (`models.py`, `forms.py`,
`views.py`, `urls.py`, `admin.py`, `templates/<app>/`, `tests.py`).
