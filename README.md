# Campus Desk — Student Management System

A server-rendered student records application built with Django. It focuses on straightforward CRUD workflows, account authentication, accessible templates, and environment-based deployment configuration.

## Features

- Account registration with Django's built-in password validation and password hashing.
- Student records scoped to the account that created them.
- Staff users can administer the full directory, including records created before account ownership was introduced.
- Search, sorting, and pagination.
- Add, edit, and delete student records.
- JPG, PNG, and WebP profile images with size and image-decoding validation.
- Responsive dashboard, directory, forms, and authentication pages.
- CSRF-protected forms and POST-only logout/deletion actions.
- Production-oriented security settings and WhiteNoise static-file serving.

## Stack

| Layer | Technology |
| --- | --- |
| Backend | Python, Django |
| UI | Django Templates, HTML, CSS |
| Database | SQLite by default |
| Static files | WhiteNoise |
| Application server | Gunicorn |

## Local setup

Use Python 3.12+ and a virtual environment.

```bash
git clone https://github.com/Rudra0075-ms/Student_Management_System.git
cd Student_Management_System
python -m venv .venv
```

Windows PowerShell: `.venv\\Scripts\\Activate.ps1`

macOS/Linux: `source .venv/bin/activate`

Install dependencies:

```bash
pip install -r requirements.txt
```

PowerShell development environment:

```powershell
$env:DEBUG = "True"
$env:DJANGO_SECRET_KEY = "local-development-only-change-this-secret"
$env:ALLOWED_HOSTS = "127.0.0.1,localhost"
```

Run migrations, create the first staff account, and start Django:

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000/. A staff user can manage the full directory. Accounts created through the signup page can manage only the student records they create.

## Production environment

Configure these values in your hosting provider. Never commit real secrets or a production `.env` file.

| Variable | Purpose |
| --- | --- |
| `DJANGO_SECRET_KEY` | Long, random Django secret key |
| `DEBUG` | Must be `False` |
| `ALLOWED_HOSTS` | Comma-separated hostnames (no scheme) |
| `CSRF_TRUSTED_ORIGINS` | Comma-separated origins including `https://` |
| `SECURE_SSL_REDIRECT` | Keep `True` when HTTPS is configured |
| `SECURE_HSTS_SECONDS` | HSTS duration; enable after HTTPS is working |

Typical deployment commands:

```bash
python manage.py migrate
python manage.py collectstatic --noinput
gunicorn student_project.wsgi:application
```

Use persistent storage for SQLite and uploaded media, or move to a managed database and object storage. Do not rely on an ephemeral host filesystem for student records or photos.

## Existing records

The ownership migration adds a nullable `created_by` field so existing rows are preserved. Records that existed before the migration have no owner and remain visible to staff accounts only. A staff user can review and assign these legacy records through Django admin.

## Security notes

- Django CSRF middleware and form tokens protect state-changing forms.
- Django authentication hashes passwords and validates new passwords.
- Regular accounts can view, edit, and delete only their own records. Staff can administer all records.
- Delete and logout endpoints accept POST only.
- Uploaded images are size-limited and decoded with Pillow to check their actual format. For public uploads, consider malware scanning and serving media from a separate origin.
- Production settings require a configured secret key, explicit allowed hosts, secure cookies, HTTPS redirect, and HSTS.
- Set a durable production database and private media storage before storing real institutional data.

## Structure

```text
student_project/
  settings.py
  urls.py
  wsgi.py
students/
  migrations/
  forms.py
  models.py
  views.py
  urls.py
  templates/students/
  static/students/
manage.py
requirements.txt
```

## License

Educational project. Review your institution's deployment and privacy requirements before storing real student information.
