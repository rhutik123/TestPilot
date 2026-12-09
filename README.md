<div align="center">

# TestPilot

**Design, execute, validate, and monitor API requests from one workspace.**

[![Python](https://img.shields.io/badge/Python-3.12%2B-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Django](https://img.shields.io/badge/Django-6.1.2-092E20?style=flat-square&logo=django&logoColor=white)](https://www.djangoproject.com/)
[![HTTPX](https://img.shields.io/badge/HTTPX-0.28.1-2F47D6?style=flat-square)](https://www.python-httpx.org/)
[![Celery](https://img.shields.io/badge/Celery-5.7.0-37814A?style=flat-square&logo=celery&logoColor=white)](https://docs.celeryq.dev/)
[![Tailwind CSS](https://img.shields.io/badge/Tailwind%20CSS-v4-06B6D4?style=flat-square&logo=tailwindcss&logoColor=white)](https://tailwindcss.com/)
[![HTMX](https://img.shields.io/badge/HTMX-2.0-3366CC?style=flat-square)](https://htmx.org/)

[About](#about-testpilot) • [Features](#features) • [Architecture](#architecture) • [Setup](#installation-and-setup) • [Testing](#running-tests) • [Security](#security-considerations)

</div>

---

## About TestPilot

**TestPilot** is a Django-based API testing and execution platform built to demonstrate practical backend engineering: HTTP fundamentals, safe outbound request execution, declarative assertions, ordered collections, environment variable substitution, background job processing, and execution analytics.

> **Note:** TestPilot is a learning-built Version 1 platform, not a replacement for commercial tools like Postman.

---

## Screenshots

Screenshots can be placed in `docs/screenshots/`:

| Screen | Expected File |
|---|---|
| Overview Dashboard | `docs/screenshots/overview.png` |
| Workspace Overview | `docs/screenshots/workspace.png` |
| Request Builder | `docs/screenshots/request-builder.png` |
| Execution Details | `docs/screenshots/execution-detail.png` |
| Execution History | `docs/screenshots/execution-history.png` |
| Analytics Dashboard | `docs/screenshots/analytics.png` |

---

## Features

| Category | Implemented Capabilities |
|---|---|
| **Workspaces & RBAC** | User-owned workspaces, `WorkspaceMember` roles (`OWNER`, `EDITOR`, `VIEWER`), and member management UI (`/workspaces/<id>/members/`). |
| **API Request Builder** | Create/edit `GET`, `POST`, `PUT`, `PATCH`, `DELETE` requests with query parameters, headers, and JSON bodies. |
| **Safe HTTP Execution** | Controlled `httpx` client with timeouts, response size limits (`1 MB`), redirect blocking, and SSRF validation. |
| **Declarative Assertions** | `TestCase` and `Assertion` models supporting status, header, JSON path, text, and response-time checks—no arbitrary Python execution. |
| **Collections & Chaining** | Ordered `Collection` execution, environment variable substitution (`{{base_url}}`), response extraction rules, and stop/continue failure policies. |
| **Background Automation** | Celery + Redis async collection execution (`CollectionRun`), `CollectionSchedule` with DB-level duplicate-dispatch locking, bounded network retries, and in-app `Notification` records. |
| **History & Analytics** | Filterable execution history (`/runs/`), pass-rate & average response time dashboard (`/runs/analytics/`), and run-to-run comparison (`/runs/compare/<id>/<other_id>/`). |
| **Extensions** | OpenAPI 3.x JSON import (`/workspaces/<id>/requests/import-openapi/`), bounded performance smoke tests (`1–10` sequential runs), and `manage.py run_collection` for CI. |

---

## Architecture

```mermaid
flowchart TD
    A[Browser / HTMX + Alpine.js] --> B[Django Views & Ownership Checks]
    B --> C[URL & SSRF Validation]
    C --> D[HTTPX Execution Service]
    D --> E[Target API]
    E --> F[Response Capture & Header Masking]
    F --> G[Declarative Assertion Evaluator]
    G --> H[(SQLite / Database)]
    B -.->|Async Collection| I[Redis Broker & Celery Worker]
    I --> D
```

* **Service-Layer Separation:** Outbound HTTP execution (`api_requests/services.py`), collection orchestration (`runs/execution.py`), and reporting (`runs/reporting.py`) live outside Django views so they can be tested independently.
* **Background Processing:** `runs/tasks.py` runs `CollectionRun` jobs via Celery + Redis, retrying only transient network errors (`httpx.RequestError`, `ConnectionError`, `TimeoutError`) with exponential backoff.

---

## Technology Stack

| Technology | Version | Purpose |
|---|---|---|
| **Python** | 3.12+ | Backend language |
| **Django** | 6.1.2 | Web framework, ORM, auth, templates |
| **HTTPX** | 0.28.1 | Controlled outbound HTTP client |
| **Celery** | 5.7.0 | Asynchronous task execution |
| **Redis** | 8.2.0 | Celery message broker & result backend |
| **Tailwind CSS** | v4 (`pytailwindcss` 0.4.2) | Utility-first styling (compiled CLI) |
| **HTMX** | 2.0.4 | Server-driven partial refreshes |
| **Alpine.js** | 3.14.8 | Theme toggle & `Ctrl+K` command palette |
| **SQLite** | Built-in | Default local database |

---

## Project Structure

```text
TestPilot/
├── api_requests/        # APIRequest model, SSRF-safe HTTPX executor, OpenAPI importer
├── config/              # Django settings, root URLs, Celery app config
├── request_collections/ # Collection & CollectionRequest ordering + extraction rules
├── runs/                # Run, CollectionRun, CollectionSchedule, Notification, tasks, reporting
├── test_cases/          # TestCase, Assertion, and declarative evaluator
├── workspaces/          # Workspace, Environment, and WorkspaceMember (RBAC)
├── templates/           # Django HTML templates (light/dark Editorial Swiss UI)
├── static/css/          # Tailwind CSS v4 input.css and compiled app.css
├── .github/workflows/   # GitHub Actions CI workflow (ci.yml)
├── .env.example         # Environment variable template
├── SECURITY_REVIEW.md   # Security & reliability checklist
└── manage.py
```

---

## Installation and Setup

### Prerequisites
* Python 3.12+
* Git
* Redis server (optional for local development if `CELERY_TASK_ALWAYS_EAGER=True`)

### Windows (PowerShell)

```powershell
git clone https://github.com/rhutik123/TestPilot.git
cd TestPilot
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python manage.py migrate
python manage.py createsuperuser
.\.venv\Scripts\tailwindcss.exe -i static/css/input.css -o static/css/app.css --minify
python manage.py runserver 8000
```

### Linux / macOS

```bash
git clone https://github.com/rhutik123/TestPilot.git
cd TestPilot
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py createsuperuser
tailwindcss -i static/css/input.css -o static/css/app.css --minify
python manage.py runserver 8000
```

*(Optional) Start a Celery worker in a separate terminal when Redis is running:*
```bash
celery -A config worker -l info
```

---

## Environment Variables

Create a local `.env` file from `.env.example` (never commit `.env`):

| Variable | Purpose | Required |
|---|---|---|
| `DJANGO_SECRET_KEY` | Django cryptographic signing key | In production |
| `DJANGO_DEBUG` | `True` for local dev, `False` in production | No (default: `True`) |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated allowed hostnames | In production |
| `CELERY_BROKER_URL` | Redis broker URL (e.g. `redis://localhost:6379/0`) | When using Celery |
| `CELERY_RESULT_BACKEND` | Redis result backend URL | When using Celery |
| `CELERY_TASK_ALWAYS_EAGER` | Set `True` to run Celery tasks synchronously in tests | No (default: `False`) |

---

## Running Tests

```powershell
# Django system checks
.\.venv\Scripts\python.exe manage.py check

# Run Phase 8–10 tests (Celery eager mode, reporting, CI, OpenAPI, smoke, RBAC)
.\.venv\Scripts\python.exe manage.py test runs.test_p08 runs.test_p09 runs.test_p10

# Run full test suite
.\.venv\Scripts\python.exe manage.py test
```

---

## Security Considerations

* **Authentication & Ownership:** Views require `@login_required` and filter querysets by `workspace__owner=request.user`.
* **SSRF Protection:** `validate_url()` blocks private, link-local, and cloud metadata IPs (`169.254.169.254`). Loopback (`127.0.0.1` / `localhost`) is permitted only when `DEBUG=True` for local target testing.
* **Request Limits:** `10s` timeout, `1 MB` max request/response size, and automatic redirects disabled.
* **Secret Redaction:** Sensitive headers (`Authorization`, `Cookie`, `Set-Cookie`) are masked in stored snapshots and assertion results.
* **Known Limitation:** `DEBUG=True` and SQLite are configured for local development; production deployment requires `DEBUG=False`, a dedicated database (e.g., PostgreSQL), and HTTPS termination.

---

## Roadmap

- [x] Workspaces, Environments & Authentication
- [x] Request Builder & SSRF-Safe HTTPX Executor
- [x] Declarative Assertions & Test Cases
- [x] Ordered Collections & Variable Chaining
- [x] Celery + Redis Async Execution, Scheduling & Notifications
- [x] Execution History, Analytics Dashboard & Regression Comparison
- [x] Tailwind CSS v4 + HTMX + Alpine.js UI Overhaul
- [x] CI Command, OpenAPI Import, Smoke Tests & Workspace RBAC

---

## Author

**Rhutik Bhoir** — [github.com/rhutik123](https://github.com/rhutik123)  
Repository: [https://github.com/rhutik123/TestPilot](https://github.com/rhutik123/TestPilot)

## License

No `LICENSE` file is currently included in this repository.
