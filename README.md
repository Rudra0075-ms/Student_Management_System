# Campus Desk — Student Management System

A server-rendered Django application for managing student records, with account-scoped access, staff administration, validated image uploads, and a responsive interface.

## Stack

- Python 3.12+
- Django 6.1.3
- PostgreSQL in production; SQLite for local development
- Gunicorn and WhiteNoise
- Django Templates, HTML, CSS

## Features

- Signup, login, logout, password validation, and Django password hashing
- Student records isolated by creator; staff can administer the complete directory
- Search, sorting, pagination, and student CRUD
- Validated JPG, PNG, and WebP uploads (maximum 5 MB)
- POST-only delete/logout operations and CSRF-protected forms
- Database-backed readiness endpoint at `/health/`
- Production HTTPS, secure cookies, HSTS, and environment-based secrets
- GitHub Actions production configuration checks and automated tests

## Run locally (Windows PowerShell)

```powershell
git clone https://github.com/Rudra0075-ms/Student_Management_System.git
cd Student_Management_System
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Set local environment variables in the current PowerShell session:

```powershell
$env:DJANGO_SECRET_KEY = "local-development-only-change-this-secret"
$env:DEBUG = "True"
$env:ALLOWED_HOSTS = "127.0.0.1,localhost"
```

Run migrations and start Django:

```powershell
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000. Readiness: http://127.0.0.1:8000/health/.

## Production deployment (Render)

This repository contains a Django backend. **GitHub Pages cannot run Django, authentication, or database-backed views.** Deploy this app as a Render Web Service (or another Python-capable host).

### 1. Create persistent infrastructure

1. Create a managed PostgreSQL database in Render.
2. Create a Python Web Service connected to this repository and the `main` branch.
3. Build command: `bash build.sh`.
4. Start command: `gunicorn student_project.wsgi:application --bind 0.0.0.0:$PORT --workers 2 --timeout 60`.
5. Health check path: `/health/`.
6. If using local profile-photo uploads, attach a persistent disk mounted at `/var/data` and set `MEDIA_ROOT=/var/data/media`. Private object storage is the better long-term option.

### 2. Configure environment variables

Set these in the Web Service dashboard. Never put production secrets in Git.

| Variable | Value |
| --- | --- |
| `DJANGO_SECRET_KEY` | Generate a unique secret in the hosting dashboard |
| `DEBUG` | `False` |
| `ALLOWED_HOSTS` | Render hostname, without `https://` |
| `CSRF_TRUSTED_ORIGINS` | Full HTTPS origin, e.g. `https://your-app.onrender.com` |
| `DATABASE_URL` | Internal connection URL from managed PostgreSQL |
| `SECURE_SSL_REDIRECT` | `True` |
| `SECURE_HSTS_SECONDS` | `31536000` |
| `MEDIA_ROOT` | `/var/data/media` when using a persistent disk |

### 3. Apply migrations and create the admin

Configure the host's pre-deploy/release command as `python manage.py migrate`, or run it once from the service shell after connecting the database. Then create the staff account:

```bash
python manage.py createsuperuser
python manage.py check --deploy
```

Do not run migrations concurrently from every Gunicorn worker.

### Persistence, backups, and cost

- The app now refuses to start in production without `DATABASE_URL`; use managed PostgreSQL, not SQLite on an ephemeral filesystem.
- Uploaded photos need a persistent disk or private object storage. Normal ephemeral filesystems lose uploads on redeploy/restart.
- Render free web services can spin down, and free Postgres databases expire. For real production use, select durable database and always-on service plans; review current billing before provisioning.
- Configure automated database backups and test restoring one before storing real student data.
- A persistent disk is single-instance storage and affects deployment availability; object storage is preferable if you later scale horizontally.

## Security and operations

- Never commit `.env`, production secrets, database URLs, or uploaded media.
- Keep `DEBUG=False`, HTTPS enabled, and allowed hosts explicit in production.
- Run `python manage.py check --deploy` against production settings before release.
- Restrict hosting-dashboard and admin access; maintain database and media backups.
- Review institutional privacy requirements before storing real student information.

## Useful commands

```bash
python manage.py check
python manage.py check --deploy
python manage.py test
python manage.py collectstatic --noinput
python manage.py migrate
```
