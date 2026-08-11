# AlumniNexus

A Django platform connecting students and alumni through job referrals, a
shared resource bank, mock interview booking, podcasts, alumni-authored
success stories/reviews/interview experiences, and real-time chat — with
separate dashboards and permissions per role (Student / Alumni / Admin).

## Stack

Django 5.2 · PostgreSQL (SQLite for local dev) · Django Channels (real-time
chat over WebSockets) · server-rendered templates with Bootstrap 5 via CDN —
no Node build step anywhere in this project.

## Getting started

```bash
python -m venv .venv
.venv/Scripts/activate        # .venv\Scripts\Activate.ps1 on PowerShell
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py runserver
```

That's it — no Postgres, Redis, or Docker required to run this locally.
`.env` defaults `DATABASE_URL` to a local SQLite file, and
`config/settings/dev.py` points chat at Django Channels' in-process layer
instead of Redis. Both are single-process only (fine for `runserver`, not for
anything beyond it — see **Deploying to production** below for the real
setup).

Visit http://127.0.0.1:8000.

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

1. Provision a real PostgreSQL database and a Redis instance (Channels needs
   Redis once you're running more than one process).
2. Set real environment variables (see `.env.example`): `SECRET_KEY`,
   `ALLOWED_HOSTS`, `DATABASE_URL`, `REDIS_URL`, and, if using S3 for
   uploads, `USE_S3=True` plus the `AWS_*` variables.
3. Set `DJANGO_SETTINGS_MODULE=config.settings.production`.
4. Because chat runs over WebSockets, the app must be served by an **ASGI**
   server end-to-end — `daphne` (already in `requirements.txt`), not a
   WSGI-only server like plain gunicorn without an ASGI worker:
   ```bash
   python manage.py migrate
   python manage.py collectstatic --noinput
   daphne -b 0.0.0.0 -p 8000 config.asgi:application
   ```
   (`Procfile` runs these same steps automatically if you're deploying to a
   Heroku-style host that reads one — note that **Render does not execute a
   Procfile's `release:` step**, so on Render specifically, migrations have
   to run as part of the build or start command instead — see below.)

### Deploying to Render

`render.yaml` in the repo root is a Render Blueprint — push it and Render
provisions the web service (and a Redis instance) from it directly, no
manual dashboard clicking required for the basics. It already wires
`buildCommand` to run `migrate` on every deploy.

You still need to, once, in the Render dashboard:
- Add a PostgreSQL database (Render's own, or any reachable Postgres) and
  set `DATABASE_URL` to its connection string — `render.yaml` leaves this
  `sync: false`, meaning Render will prompt you for the value rather than
  it living in the repo.
- Set `ALLOWED_HOSTS` to your `*.onrender.com` domain (also not in the repo).

**Creating the first Admin account:** Render's free plan has no Shell access,
so you can't just run `python manage.py createsuperuser` interactively.
`render.yaml`'s `startCommand` already handles this instead — set
`DJANGO_SUPERUSER_EMAIL`, `DJANGO_SUPERUSER_PASSWORD`, and
`DJANGO_SUPERUSER_NAME` in the dashboard's Environment tab, redeploy, log in
once, then delete `DJANGO_SUPERUSER_PASSWORD` (the account already exists;
it doesn't need to keep sitting in an env var). It's safe to leave this in
the start command permanently — it no-ops once the account exists.

In-product "Admin" accounts beyond the first are otherwise only created by
promoting an existing user from another admin's dashboard
(`/management/users/`), never via self-registration.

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
