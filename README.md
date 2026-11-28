# Student Management System

A server-rendered student records application built with Django. The project focuses on the everyday workflows of a small academic administration workspace: account access, student records, search, sorting and pagination.

## Features

- Sign up and sign in using Django authentication.
- Create, view, update and delete student records.
- Keep regular users' records separate by account.
- Give staff users an administrative view across records.
- Search by student name or email.
- Sort and paginate the student directory.
- Upload student profile images with basic size and image-type validation.
- Use CSRF-protected forms and Django password validators.

## Technology

- Python
- Django
- Django ORM
- SQLite (default development database)
- Django templates, HTML and CSS
- WhiteNoise for static-file serving

## Project layout

```text
Student_Management_System/
├── manage.py
├── student_project/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
├── students/
│   ├── migrations/
│   ├── static/students/
│   ├── templates/students/
│   ├── forms.py
│   ├── models.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
├── requirements.txt
└── README.md
```

## Run locally

### 1. Clone and enter the repository

```bash
git clone https://github.com/Rudra0075-ms/Student_Management_System.git
cd Student_Management_System
```

### 2. Create and activate a virtual environment

Windows PowerShell:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

macOS / Linux:

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set development environment variables

Windows PowerShell:

```powershell
$env:DEBUG = "True"
$env:DJANGO_SECRET_KEY = "local-development-only-change-this"
```

macOS / Linux:

```bash
export DEBUG=True
export DJANGO_SECRET_KEY="local-development-only-change-this"
```

Use a fresh, randomly generated secret for any deployed environment. Do not commit real secrets to Git.

### 5. Apply migrations and create a staff account

```bash
python manage.py migrate
python manage.py createsuperuser
```

Run the application:

```bash
python manage.py runserver
```

Open http://127.0.0.1:8000/ in your browser.

## Account and record access

New accounts are created as regular users. A regular user can view and manage only the student records created under their account. Staff users can access all records and are intended for administrative work.

The ownership migration adds an optional owner field so existing databases can be upgraded without deleting student rows. Records created before ownership was introduced have no owner; they remain visible to staff users and are not displayed to regular accounts. A staff user can assign an owner through Django Admin.

## Deployment configuration

Set these values in the hosting provider's environment-variable settings:

| Variable | Purpose |
| --- | --- |
| `DEBUG` | Set to `False` in production. |
| `DJANGO_SECRET_KEY` | A long, random, private Django secret. |
| `ALLOWED_HOSTS` | Comma-separated hostnames served by this deployment. Do not use `*`. |
| `CSRF_TRUSTED_ORIGINS` | Comma-separated full origins, including `https://`. |
| `SESSION_COOKIE_SECURE` | Set to `True` when served over HTTPS. |
| `CSRF_COOKIE_SECURE` | Set to `True` when served over HTTPS. |
| `SECURE_SSL_REDIRECT` | Set to `True` after HTTPS is configured correctly. |
| `SECURE_HSTS_SECONDS` | Enable HSTS only after confirming HTTPS works for the whole site. |

If the host terminates TLS in front of Django, set `USE_X_FORWARDED_HOST=True` only when the proxy is trusted and correctly sets `X-Forwarded-Proto`.

Before production use, configure a persistent production database and private media storage. The default SQLite database and local `media/` folder are intended for development, not multi-instance deployment. Configure backups and test restoring them.

## Security notes

The application uses Django's authentication, password hashing, password validators, CSRF middleware, session middleware and ORM. Regular-user record access is scoped by ownership, and logout and delete actions require POST requests.

This is a learning project, not a security certification. Before handling real student information, review Django's deployment checklist, add automated tests to CI, configure rate limiting and monitoring, protect uploaded media behind authenticated access, and verify the host's database and backup security.

Uploaded media and generated static assets are excluded from new commits. Do not put student photos, database files, credentials or production secrets in the repository.

## Tests

```bash
python manage.py test
python manage.py check --deploy
```

Run the tests with the same environment variables used by your local development setup. Resolve all deployment-check warnings for the actual hosting environment before releasing.

## License

For educational and learning purposes.
