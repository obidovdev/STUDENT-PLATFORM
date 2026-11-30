# Student Profile & Attendance System

Role-based student profile management, lesson scheduling, and course-filtered attendance tracking built with **Django 6.1**, **Python 3.12**, **Celery**, and **Redis**.

## Architecture & Key Capabilities

- **Role-Based Access Control (`CustomUser`)**: UUID primary keys, explicit `teacher` and `student` roles, and view-level authorization guards.
- **Asynchronous OTP Flow**: Background OTP email delivery via **Celery** and **Redis** paired with `UserOTP` verification.
- **Teacher Workflow**: Lesson creation, session listing, and direct transition into per-lesson attendance management.
- **Student Filtering & Course Resolution**: Infers course level (`4` -> 4-kurs, `3` -> 3-kurs, `2` -> 2-kurs) from student usernames and filters student lists on attendance views. Saving a filtered roster updates only the displayed student subset while preserving existing records for other courses.
- **Student Profile & History**: Dedicated profile and edit views, avatar support, and attended lesson records.
- **Batch Student Onboarding (`import_students`)**: Idempotent management command for bulk student creation with duplicate checks and configurable limits.

## Stack

- **Runtime & Framework**: Python 3.12, Django 6.1.3
- **Environment & Packages**: `uv`
- **Task Queue & Broker**: Celery, Redis
- **Storage**: SQLite (local development)

## Repository Layout

```text
├── config/                  # Settings URL routing and Celery app
├── templates/
│   └── users/
│       ├── profile.html
│       ├── edit_profile.html
│       ├── teacher.html
│       └── attendance.html
├── users/
│   ├── management/
│   │   └── commands/
│   │       └── import_students.py
│   ├── models.py            # CustomUser UserOTP Lesson Attendance
│   ├── views.py             # Auth profile teacher attendance endpoints
│   ├── forms.py
│   ├── service.py           
│   └── urls.py
└── manage.py
```

## Local Setup

### 1. Environment & Database

```bash
uv sync
uv run python manage.py makemigrations
uv run python manage.py migrate
uv run python manage.py createsuperuser
```

### 2. Broker & Worker

```bash
sudo systemctl start redis-server
redis-cli ping
uv run celery -A config worker -l info
```

### 3. Application Server

```bash
uv run python manage.py runserver
```

## Student Onboarding

Example command using a sample password (`Example123`):

```bash
uv run python manage.py import_students students.csv --password "Example123" --limit 30
```

## Course Mapping

| Token | Course |
| :--- | :--- |
| `ABT4` | 4 |
| `ABT3` | 3 |
| `ABT2` | 2 |

## Author

**Sardor Obidov** (`@obidovdev`) — Telegram: `@srdpy` · [obidovdev.uz](https://obidovdev.uz)