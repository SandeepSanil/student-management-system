# Student Management System

A Django MVT application for managing students, courses, enrollments, and reports
using the existing `student_management_system` MySQL database.

## Setup

1. Install Python and MySQL Community Server, and ensure the existing database and
   its `students`, `courses`, and `enrollments` tables are available.
2. Create and activate a virtual environment, then install dependencies:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

3. Set `MYSQL_PASSWORD` in your PowerShell environment before running Django.
   The application reads credentials from environment variables and does not
   store or load passwords from source files. `.env.example` documents the
   available settings; it is not loaded automatically. For example:

   ```powershell
   $env:MYSQL_PASSWORD = "your-local-mysql-password"
   $env:DJANGO_SECRET_KEY = "your-long-random-secret"
   $env:DJANGO_DEBUG = "true"
   ```

   Set `MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_USER`, and `MYSQL_DATABASE` only if
   your local connection differs from the defaults.
4. Start the server with `python manage.py runserver` and open
   `http://127.0.0.1:8000/`.

The application maps the existing tables as unmanaged Django models. It never
creates, alters, or drops these tables. Do not run `migrate` against the
production database. Database-level schema changes are outside the scope of
this application.
