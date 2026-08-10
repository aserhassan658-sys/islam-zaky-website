# Islam Zaky Website - Production Preparation

This folder contains the production-ready backend/deployment files prepared from the current Flask backend.

## Included

- app.py — Flask backend with debug disabled and production security settings.
- wsgi.py — WSGI entry point for production servers.
- requirements.txt — production Python dependencies.
- Procfile — production start command.
- .gitignore — prevents secrets, SQLite database, caches, and virtual environments from being committed.
- .env.example — documents the production environment variables.
- DEPLOYMENT_README.md — this file.

## Important

The existing templates/ and static/ folders from the current working project must remain exactly where they are in the real project. They were not reconstructed here from snippets.

Do NOT publish database.db to a public Git repository.

For production, set:

PRODUCTION=1
ISLAM_ZAKY_SECRET_KEY=<long random secret>

The production server should be HTTPS behind the hosting provider.

Local test:

python app.py

Production WSGI command:

gunicorn wsgi:application
