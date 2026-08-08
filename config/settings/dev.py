from .base import *  # noqa: F401,F403

DEBUG = True
ALLOWED_HOSTS = ["*"]

# Zero-infra local dev: no Postgres/Redis/Docker required. DATABASE_URL in
# .env defaults to a local SQLite file, and chat uses Django's in-process
# channel layer instead of Redis. Both are single-process only — fine for
# `runserver`, not for anything beyond it. Point .env at real Postgres/Redis
# (or use docker-compose) if you want production-parity locally instead.
CHANNEL_LAYERS = {"default": {"BACKEND": "channels.layers.InMemoryChannelLayer"}}
