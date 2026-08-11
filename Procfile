
# `release:` only runs on Heroku-style platforms. Render does NOT execute it,
# so `web:` folds migrate/collectstatic/admin-bootstrap in directly — this is
# what actually runs on every boot regardless of platform. Safe to run every
# time: migrate is idempotent, and createsuperuser no-ops (via `|| true`) once
# the account already exists. Set DJANGO_SUPERUSER_EMAIL/_PASSWORD/_NAME as
# env vars to have it create your first admin automatically; unset
# DJANGO_SUPERUSER_PASSWORD afterward once you've logged in once.
release: python manage.py migrate --noinput && python manage.py collectstatic --noinput
web: python manage.py migrate --noinput && (python manage.py createsuperuser --noinput || true) && python manage.py collectstatic --noinput && daphne -b 0.0.0.0 -p $PORT config.asgi:application
