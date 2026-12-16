<div align="center">

# 🚀 TestPilot

### Design. Execute. Validate. Monitor.

A Django-based API testing and execution platform for building HTTP requests, creating reusable test collections, validating API responses, automating test execution and monitoring results.

<br>

![Python](https://img.shields.io/badge/Python-3.12%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-6.1.2-092E20?style=for-the-badge&logo=django&logoColor=white)
![HTTPX](https://img.shields.io/badge/HTTPX-0.28.1-2F47D6?style=for-the-badge)
![Celery](https://img.shields.io/badge/Celery-5.7.0-37814A?style=for-the-badge&logo=celery&logoColor=white)
![Redis](https://img.shields.io/badge/Redis-8.2.0-DC382D?style=for-the-badge&logo=redis&logoColor=white)
![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-4-06B6D4?style=for-the-badge&logo=tailwindcss&logoColor=white)
![HTMX](https://img.shields.io/badge/HTMX-2.0-3366CC?style=for-the-badge)

<br>

**API Testing · Request Automation · Declarative Assertions · Execution Analytics**

</div>

---

# 📖 Table of Contents

- [Overview](#-overview)
- [The Problem](#-the-problem)
- [Core Features](#-core-features)
- [Technology Stack](#-technology-stack)
- [Application Architecture](#-application-architecture)
- [Project Structure](#-project-structure)
- [Installation and Setup](#-installation-and-setup)
- [Environment Configuration](#-environment-configuration)
- [Running the Application](#-running-the-application)
- [Using TestPilot](#-using-testpilot)
- [API Execution Engine](#-api-execution-engine)
- [Assertions and Validation](#-assertions-and-validation)
- [Collections and Variable Chaining](#-collections-and-variable-chaining)
- [Background Execution](#-background-execution)
- [OpenAPI Import](#-openapi-import)
- [Performance Smoke Testing](#-performance-smoke-testing)
- [Workspace Management and RBAC](#-workspace-management-and-rbac)
- [Database Design](#-database-design)
- [Security Architecture](#-security-architecture)
- [Testing](#-testing)
- [Continuous Integration](#-continuous-integration)
- [Management Commands](#-management-commands)
- [Limitations](#-limitations)
- [Future Improvements](#-future-improvements)
- [Developer](#-developer)

---

# 📌 Overview

**TestPilot** is a Django-based API testing and execution platform designed to simplify the process of designing, executing, validating and monitoring HTTP API requests.

It provides a centralized workspace where users can:

- Create and organize API requests.
- Configure HTTP methods, headers, query parameters and request bodies.
- Execute requests against external APIs.
- Validate responses using declarative assertions.
- Group requests into reusable collections.
- Chain data between sequential API requests.
- Execute collections asynchronously.
- Schedule recurring test runs.
- Review execution history and analytics.
- Import API definitions using OpenAPI 3.x documents.

The platform is designed around practical backend engineering concepts, including HTTP fundamentals, request validation, service-layer architecture, asynchronous task processing, database transactions, access control and application security.

TestPilot is a learning-built Version 1 platform intended to demonstrate these engineering concepts. It is not positioned as a complete replacement for established commercial API testing platforms.

---

# 🎯 The Problem

Testing APIs manually becomes increasingly difficult as applications grow.

Developers frequently need to:

1. Configure HTTP requests repeatedly.
2. Maintain authentication headers and environment variables.
3. Execute related endpoints in a particular order.
4. Validate response status codes and JSON structures.
5. Verify response times.
6. Repeat the same test scenarios after code changes.
7. Compare results between different executions.
8. Share API testing workflows with other developers.

Manually repeating these operations can introduce inconsistencies and consume development time.

TestPilot addresses these problems by providing reusable API requests, declarative validation rules, ordered collections, variable extraction and automated execution.

---

# ✨ Core Features

## 1. 🌐 API Request Builder

Create and manage HTTP requests through a structured interface.

### Supported HTTP Methods

| Method | Purpose |
|---|---|
| GET | Retrieve resources |
| POST | Create resources |
| PUT | Replace resources |
| PATCH | Partially update resources |
| DELETE | Remove resources |

### Request Configuration

Each API request supports:

- Request name.
- Description.
- Target URL.
- HTTP method.
- Query parameters.
- Request headers.
- Request body.
- Body type.

### Supported Body Types

- None
- JSON
- Text
- Form data

### Request Execution

The application executes requests through a controlled HTTPX service.

The execution layer handles:

- URL validation.
- HTTP method selection.
- Query parameters.
- Request headers.
- Request body transmission.
- Connection errors.
- Response capture.
- Execution timing.
- Response size restrictions.

Request configuration is stored so that requests can be executed repeatedly.

---

## 2. 🧪 Declarative API Assertions

TestPilot allows users to define validation rules without writing arbitrary Python code.

Assertions are associated with API requests through reusable Test Cases.

### Supported Assertion Types

| Assertion | Purpose |
|---|---|
| Status Equals | Validate HTTP response status |
| Header Exists | Check whether a response header exists |
| Header Equals | Compare a response header value |
| JSON Path Exists | Verify that a JSON field exists |
| JSON Path Equals | Compare a JSON field with an expected value |
| Contains Text | Check whether response text contains a value |
| Response Time Less Than | Validate execution time against a threshold |

### Example Test Case

Suppose an API returns:

```json
{
  "id": 101,
  "name": "Test Product",
  "price": 2499,
  "available": true
}
```

A TestPilot test case could contain:

```text
Test Case: Validate Product API

Assertions:

1. Status Equals
   Expected: 200

2. JSON Path Exists
   Path: id

3. JSON Path Equals
   Path: name
   Expected: Test Product

4. JSON Path Equals
   Path: available
   Expected: true

5. Response Time Less Than
   Expected: 1000 ms
```

Each assertion is evaluated independently.

Results are stored so that users can review which conditions passed or failed.

### Why Declarative Assertions?

Instead of allowing users to execute arbitrary Python code, TestPilot uses predefined assertion types and controlled evaluation logic.

This makes the validation system easier to understand, test and secure.

---

## 3. 📦 API Collections

Collections group related API requests into reusable execution workflows.

A collection can contain multiple requests arranged in a defined order.

### Example Collection

```text
User Management API Tests
│
├── 1. Register User
│      POST /api/register/
│
├── 2. Login User
│      POST /api/login/
│
├── 3. Retrieve Profile
│      GET /api/profile/
│
├── 4. Update Profile
│      PATCH /api/profile/
│
└── 5. Delete User
       DELETE /api/users/{{user_id}}/
```

### Collection Features

- Create collections.
- Add existing API requests.
- Configure execution order.
- Remove requests.
- Reorder collection items.
- Execute requests sequentially.
- Stop execution after a failure.
- Continue execution after a failure.
- Review individual step results.

### Execution Policies

**Stop on Failure**

Execution stops when a request encounters a network error or failed assertion.

Remaining requests are marked as skipped.

**Continue on Failure**

The collection continues executing subsequent requests even if an earlier step fails.

The final collection result reflects the failed steps.

---

## 4. 🔗 Environment Variables and Request Chaining

TestPilot supports environment variables that can be substituted into request configuration.

### Variable Syntax

```text
{{variable_name}}
```

### Example Environment

```json
{
  "base_url": "https://api.example.com",
  "api_version": "v1",
  "user_id": "101"
}
```

A request can use:

```text
{{base_url}}/{{api_version}}/users/{{user_id}}/
```

At execution time, TestPilot resolves the placeholders using the selected environment.

### Response Extraction Rules

Collection requests can extract values from previous responses and store them in runtime variables.

Example:

**Step 1 — Create a user**

Request:

```http
POST {{base_url}}/users/
```

Response:

```json
{
  "id": 101,
  "name": "Rhutik"
}
```

Extraction rule:

```text
Source: Response JSON
Path: id
Variable: user_id
```

**Step 2 — Retrieve the created user**

Request:

```http
GET {{base_url}}/users/{{user_id}}/
```

The extracted value is substituted into the next request.

This allows collections to execute multi-step workflows without manually copying response values.

---

## 5. ⚡ Asynchronous Execution with Celery and Redis

Long-running API collections can be executed in the background.

TestPilot uses Celery and Redis for asynchronous task processing.

### Capabilities

- Queue collection executions.
- Track execution status.
- Store collection run summaries.
- Retry transient network failures.
- Generate in-app notifications.
- Schedule recurring collection executions.
- Prevent duplicate schedule dispatches using database-level locking.

### Execution Lifecycle

```text
User Starts Collection
          |
          v
CollectionRun Created
          |
          v
Task Submitted to Celery
          |
          v
Redis Message Broker
          |
          v
Celery Worker
          |
          v
Sequential API Execution
          |
          v
Assertion Evaluation
          |
          v
Execution Summary Saved
          |
          v
In-App Notification
```

### Retry Behaviour

Transient network failures are retried using exponential backoff.

The configured task allows a maximum of three retries.

The retry mechanism is restricted to network-related failures rather than retrying every possible application exception.

---

## 6. 📊 Execution History and Analytics

TestPilot stores execution records for later inspection.

### Execution History

Users can review:

- API request name.
- HTTP method.
- Request URL.
- HTTP status code.
- Response time.
- Execution timestamp.
- Assertion results.
- Network failures.
- Error information.

History supports filtering and reviewing previous executions.

### Analytics Dashboard

The analytics dashboard provides:

- Total execution information.
- Pass rates.
- Average response times.
- Execution summaries.

### Run Comparison

TestPilot supports comparison between two execution records.

This helps identify changes in:

- HTTP status.
- Response time.
- Assertion results.
- Execution outcomes.

### Collection Run Reports

Collection execution summaries include:

- Total steps.
- Executed steps.
- Passed steps.
- Failed steps.
- Skipped steps.

---

## 7. 🔄 OpenAPI 3.x Import

TestPilot supports importing API definitions from OpenAPI 3.x JSON documents.

The importer helps convert existing API documentation into manageable API requests.

### Workflow

1. Provide an OpenAPI JSON document.
2. Parse the API specification.
3. Extract supported operations.
4. Generate corresponding API request records.
5. Organize imported requests within the selected workspace.

This reduces repetitive manual request creation when working with documented APIs.

---

## 8. 🚦 Performance Smoke Testing

TestPilot includes bounded sequential performance smoke testing.

### Capabilities

- Execute repeated API requests.
- Run between 1 and 10 sequential iterations.
- Record execution times.
- Review response outcomes.
- Observe basic response-time behaviour.

This feature is intended for lightweight smoke testing.

**It is not a load-testing or stress-testing engine.**

---

## 9. 👥 Workspaces and Role-Based Access Control

TestPilot organizes API testing work through workspaces.

Each workspace contains related requests, collections and environments.

### Workspace Roles

| Role | Permissions |
|---|---|
| Owner | Full workspace control |
| Editor | Create and modify workspace resources |
| Viewer | Read-only access |

### Capabilities

- Create workspaces.
- Manage workspace members.
- Assign member roles.
- Control access to requests.
- Organize API collections.
- Manage environments.
- Protect workspace-owned data.

Ownership checks are enforced in the Django views and querysets.

---

# 🛠️ Technology Stack

| Category | Technology | Purpose |
|---|---|---|
| Language | Python 3.12+ | Backend development |
| Backend | Django 6.1.2 | Web framework, ORM and authentication |
| HTTP Client | HTTPX 0.28.1 | Outbound HTTP execution |
| Task Queue | Celery 5.7.0 | Asynchronous task execution |
| Message Broker | Redis 8.2.0 | Task queue and result backend |
| Database | SQLite | Default local database |
| Frontend Styling | Tailwind CSS 4 | Utility-first styling |
| Dynamic UI | HTMX 2.0.4 | Server-driven partial updates |
| JavaScript | Alpine.js 3.14.8 | Lightweight frontend interactions |
| Testing | Django Test Framework | Automated backend testing |
| CI/CD | GitHub Actions | Automated test execution |

---

# 🏛️ Application Architecture

TestPilot follows a modular Django architecture.

Business logic is separated from request handling so that important operations can be tested independently of the UI.

### High-Level Architecture

```text
                     USER
                       |
                       v
                 WEB BROWSER
                       |
                 HTMX / Alpine.js
                       |
                       v
                 DJANGO VIEWS
                       |
             +---------+---------+
             |         |         |
             v         v         v
          Workspace  Requests  Collections
             |         |         |
             +---------+---------+
                       |
                       v
                SERVICE LAYER
                       |
          +------------+------------+
          |            |            |
          v            v            v
      URL / SSRF    HTTPX       Assertion
      Validation   Execution    Evaluation
          |            |            |
          +------------+------------+
                       |
                       v
                  DATABASE
                       |
                       |
              Background Execution
                       |
                       v
                    CELERY
                       |
                       v
                    REDIS
                       |
                       v
                CELERY WORKER
                       |
                       v
             Collection Execution
```

### Service Layer Separation

The application separates several responsibilities:

| Component | Responsibility |
|---|---|
| `api_requests/services.py` | URL validation and HTTP execution |
| `runs/execution.py` | Request and collection orchestration |
| `runs/services.py` | Run persistence and sensitive-value redaction |
| `runs/reporting.py` | Execution reporting |
| `runs/variables.py` | Environment substitution and extraction |
| `test_cases/services.py` | Declarative assertion evaluation |
| `api_requests/openapi_import.py` | OpenAPI document import |

This structure keeps business logic reusable and easier to test.

---

# 📂 Project Structure

```text
TestPilot/
│
├── api_requests/
│   ├── migrations/
│   ├── models.py
│   ├── forms.py
│   ├── services.py
│   ├── openapi_import.py
│   ├── views.py
│   ├── urls.py
│   ├── tests.py
│   ├── test_services.py
│   └── test_execution_views.py
│
├── workspaces/
│   ├── migrations/
│   ├── models.py
│   ├── forms.py
│   ├── views.py
│   ├── urls.py
│   └── tests.py
│
├── request_collections/
│   ├── migrations/
│   ├── models.py
│   ├── forms.py
│   ├── views.py
│   ├── urls.py
│   └── tests.py
│
├── test_cases/
│   ├── migrations/
│   ├── models.py
│   ├── services.py
│   ├── forms.py
│   ├── views.py
│   ├── urls.py
│   └── tests.py
│
├── runs/
│   ├── migrations/
│   ├── management/
│   │   └── commands/
│   │       └── run_collection.py
│   │
│   ├── models.py
│   ├── execution.py
│   ├── services.py
│   ├── reporting.py
│   ├── variables.py
│   ├── smoke.py
│   ├── tasks.py
│   ├── views.py
│   ├── urls.py
│   ├── tests.py
│   ├── test_p07.py
│   ├── test_p08.py
│   ├── test_p09.py
│   └── test_p10.py
│
├── config/
│   ├── settings.py
│   ├── urls.py
│   ├── celery.py
│   ├── asgi.py
│   └── wsgi.py
│
├── templates/
│
├── static/
│   ├── css/
│   │   ├── input.css
│   │   └── app.css
│   └── js/
│
├── .github/
│   └── workflows/
│       └── ci.yml
│
├── .env.example
├── .gitignore
├── SECURITY_REVIEW.md
├── requirements.txt
├── manage.py
└── README.md
```

---

# ⚙️ Installation and Setup

This section explains how to install and run TestPilot on a fresh machine.

## Prerequisites

| Requirement | Version |
|---|---|
| Python | 3.12 or newer |
| pip | Latest compatible version |
| Git | Latest stable version |
| Redis | Optional for synchronous local execution |
| Operating System | Windows, Linux or macOS |

The default database is SQLite, so a separate database server is not required for local development.

## 1. Clone the Repository

```powershell
git clone https://github.com/rhutik123/TestPilot.git

cd TestPilot
```

## 2. Create a Virtual Environment

```powershell
python -m venv .venv
```

Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks script execution:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then activate the environment again.

## 3. Upgrade pip

```powershell
python -m pip install --upgrade pip
```

## 4. Install Python Dependencies

```powershell
pip install -r requirements.txt
```

The pinned dependencies include:

- Django
- HTTPX
- Celery
- Redis
- Kombu
- AMQP
- Supporting Python packages

The exact installed versions are specified in `requirements.txt`.

## 5. Configure Environment Variables

Copy the example environment file:

```powershell
Copy-Item .env.example .env
```

The included example contains:

```env
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0
CELERY_TASK_ALWAYS_EAGER=False
```

For local development without Redis, change the configuration to:

```env
CELERY_TASK_ALWAYS_EAGER=True
```

This makes Celery execute tasks synchronously in the application process instead of sending them to a Redis-backed worker.

**Note:** The application's settings use `os.environ`; the `.env` file is a configuration template and is not automatically loaded by the settings module. Export the variables in your terminal or configure them through your development environment.

## 6. Apply Database Migrations

```powershell
python manage.py migrate
```

This creates the required SQLite database and application tables.

The default database file is:

```text
db.sqlite3
```

## 7. Create an Administrator Account

```powershell
python manage.py createsuperuser
```

Follow the prompts to configure your administrator account.

## 8. Build Tailwind CSS

TestPilot uses Tailwind CSS v4 through the `pytailwindcss` CLI dependency.

### Windows PowerShell

```powershell
.\.venv\Scripts\tailwindcss.exe -i static/css/input.css -o static/css/app.css --minify
```

### Linux / macOS

```bash
tailwindcss -i static/css/input.css -o static/css/app.css --minify
```

This compiles the Tailwind input stylesheet into the CSS file served by Django.

Run the build again whenever you modify the Tailwind source file.

---

# ▶️ Running the Application

Once the dependencies, database and stylesheet are ready, start Django.

```powershell
python manage.py runserver 8000
```

Open the application:

**http://127.0.0.1:8000/**

The login page is available at:

**http://127.0.0.1:8000/accounts/login/**

### Development Workflow

```text
Developer
    |
    v
Django Development Server
    |
    v
Browser Interface
    |
    v
Workspace and API Requests
    |
    v
HTTPX Execution Service
    |
    v
External API
```

---

# ⚙️ Environment Configuration

TestPilot uses environment variables for runtime configuration.

| Variable | Purpose | Default |
|---|---|---|
| `DJANGO_SECRET_KEY` | Django cryptographic signing key | Development fallback |
| `DJANGO_DEBUG` | Enables Django debug mode | `True` |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated allowed hosts | `127.0.0.1,localhost` |
| `CELERY_BROKER_URL` | Celery message broker | `redis://localhost:6379/0` |
| `CELERY_RESULT_BACKEND` | Celery result backend | `redis://localhost:6379/0` |
| `CELERY_TASK_ALWAYS_EAGER` | Synchronous Celery execution | `False` |

### Production Configuration

For production, configure:

```env
DJANGO_SECRET_KEY=<strong-random-secret>
DJANGO_DEBUG=False
DJANGO_ALLOWED_HOSTS=your-domain.com
CELERY_BROKER_URL=redis://your-redis-host:6379/0
CELERY_RESULT_BACKEND=redis://your-redis-host:6379/0
CELERY_TASK_ALWAYS_EAGER=False
```

The production database should also be configured appropriately rather than relying on the default local SQLite database.

Never commit production secrets to GitHub.

---

# 🧪 API Execution Engine

The HTTP execution engine is implemented in:

```text
api_requests/services.py
```

It uses HTTPX to send outbound HTTP requests.

### Request Execution Flow

```text
Saved API Request
        |
        v
    URL Validation
        |
        v
 Request Size Check
        |
        v
  HTTPX Client
        |
        v
 External API
        |
        v
 Stream Response
        |
        v
 Response Size Check
        |
        v
 Store Response
```

### Execution Limits

| Setting | Limit |
|---|---|
| Request timeout | 10 seconds |
| Maximum request body | 1 MB |
| Maximum response body | 1 MB |
| Automatic redirects | Disabled |
| Allowed schemes | HTTP and HTTPS |

Responses exceeding the configured limit are truncated rather than read without bounds.

### URL Validation

Before executing an outbound request, TestPilot validates the destination.

It checks:

- URL scheme.
- Hostname.
- Port.
- Embedded URL credentials.
- IP address classification.
- DNS resolution.
- Private and reserved IP ranges.

Private and reserved network destinations are rejected.

Loopback access is permitted only in debug mode for local development.

This helps protect the application against Server-Side Request Forgery (SSRF).

---

# ✅ Assertions and Validation

Assertions are evaluated by the declarative assertion service.

Each assertion has:

- Assertion type.
- Expected value.
- Optional configuration.
- Associated Test Case.

### Example

```text
Request: GET /api/products/101/

Test Case: Product API Validation

Assertion 1:
Type: status_equals
Expected: 200

Assertion 2:
Type: json_path_exists
Expected: id

Assertion 3:
Type: json_path_equals
Path: name
Expected: Test Product

Assertion 4:
Type: response_time_less_than
Expected: 1000
```

The evaluation result records:

- Pass/fail status.
- Expected value.
- Actual value.
- Validation message.

Invalid assertion configurations are handled as failed evaluations rather than executing arbitrary user-provided code.

---

# 🔗 Collections and Variable Chaining

Collections execute requests sequentially.

The runtime environment begins with the variables configured in the selected workspace environment.

Each successful collection step can extract additional values from its response.

### Example

```text
Environment:
    base_url = https://api.example.com
```

Request 1:

```http
POST {{base_url}}/auth/login/
```

Response:

```json
{
  "token": "example-token"
}
```

Extraction rule:

```text
JSON path: token
Variable: auth_token
```

Request 2:

```http
GET {{base_url}}/profile/
```

Header:

```http
Authorization: Bearer {{auth_token}}
```

The variable is resolved during execution.

### Failure Handling

Collection execution tracks:

- Passed steps.
- Failed steps.
- Skipped steps.

When Stop on Failure is enabled, subsequent steps are skipped after a failed step.

When disabled, the remaining requests continue executing.

---

# ⚡ Background Execution

TestPilot uses Celery for background collection execution.

Redis acts as the message broker and result backend.

## 1. Install Redis

Redis must be available when asynchronous execution is enabled.

You can run Redis locally or use a hosted Redis-compatible service.

For example, with Docker:

```bash
docker run -d --name testpilot-redis -p 6379:6379 redis:8
```

Verify the container:

```bash
docker ps
```

## 2. Configure Celery

Set:

```env
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0
CELERY_TASK_ALWAYS_EAGER=False
```

## 3. Start the Celery Worker

Open a second terminal in the project root.

Activate the virtual environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

Start the worker:

```powershell
celery -A config worker -l info --pool=solo
```

The `--pool=solo` option is useful for local Windows development.

## 4. Run Django

In another terminal:

```powershell
python manage.py runserver 8000
```

The application can now submit collection execution tasks to Celery through Redis.

### Collection Scheduling

The application includes `dispatch_due_schedules` for finding and dispatching due collection schedules.

For production, this task must be triggered periodically by an appropriate scheduler.

A Celery worker alone does not automatically run the scheduling dispatcher.

### Background Processing Architecture

```text
Browser
   |
   v
Django Application
   |
   v
CollectionRun
   |
   v
Celery Task
   |
   v
Redis
   |
   v
Celery Worker
   |
   v
Collection Execution
   |
   v
Database
   |
   v
Notification
```

---

# 📄 OpenAPI Import

TestPilot includes an OpenAPI 3.x JSON importer.

The importer is implemented in:

```text
api_requests/openapi_import.py
```

The import workflow converts documented API operations into manageable API request records.

### Supported Workflow

1. Open the target workspace.
2. Navigate to request import.
3. Provide an OpenAPI JSON document.
4. Parse supported paths and operations.
5. Generate API request records.
6. Review imported requests.

The importer is useful when an API already has machine-readable OpenAPI documentation.

---

# 🚦 Performance Smoke Testing

TestPilot includes a basic sequential performance smoke-testing capability.

It executes a request repeatedly and records execution results.

### Configuration

The smoke-testing workflow supports between 1 and 10 sequential runs.

### Metrics

- Execution count.
- Response time.
- HTTP status.
- Request failures.

This feature is designed for basic response-time observation and smoke testing.

It is not intended for:

- High-concurrency testing.
- Distributed load generation.
- Stress testing.
- Large-scale benchmarking.

---

# 👥 Workspace Management and RBAC

Workspace ownership and membership are implemented in:

```text
workspaces/
```

### Roles

| Role | Access |
|---|---|
| Owner | Full workspace administration |
| Editor | Create and modify workspace resources |
| Viewer | Read-only workspace access |

### Capabilities

- Create workspaces.
- Manage workspace members.
- Assign member roles.
- Organize requests.
- Create collections.
- Configure environments.
- Restrict access to workspace resources.

Workspace ownership and membership checks are performed server-side.

---

# 🗄️ Database Design

TestPilot uses Django ORM with SQLite as its default local database.

### Main Application Models

| Model | Application | Responsibility |
|---|---|---|
| Workspace | workspaces | Workspace ownership |
| WorkspaceMember | workspaces | Workspace roles and membership |
| Environment | workspaces | Environment variables |
| APIRequest | api_requests | Saved HTTP requests |
| Collection | request_collections | Request grouping |
| CollectionRequest | request_collections | Ordered collection items |
| TestCase | test_cases | Request validation scenarios |
| Assertion | test_cases | Individual validation rules |
| Run | runs | Individual request executions |
| AssertionResult | runs | Assertion evaluation results |
| CollectionRun | runs | Collection execution records |
| CollectionSchedule | runs | Recurring collection schedules |
| Notification | runs | In-app execution notifications |

### Relationship Overview

```text
Workspace
   |
   +---- WorkspaceMember
   |
   +---- Environment
   |
   +---- APIRequest
   |       |
   |       +---- TestCase
   |       |       |
   |       |       +---- Assertion
   |       |
   |       +---- Run
   |
   +---- Collection
           |
           +---- CollectionRequest
           |
           +---- CollectionRun
                   |
                   +---- Notification
```

Django migrations manage the schema.

After changing models:

```powershell
python manage.py makemigrations
python manage.py migrate
```

Always review migrations before applying them to production.

---

# 🔒 Security Architecture

Security is a central consideration because TestPilot executes outbound HTTP requests on behalf of users.

### 1. Authentication and Ownership

- Login-protected views.
- Workspace ownership checks.
- Workspace membership checks.
- Server-side permission validation.
- Restricted resource access.

### 2. SSRF Protection

The outbound HTTP execution layer validates destinations before sending requests.

It blocks:

- Private IP destinations.
- Reserved IP ranges.
- Link-local destinations.
- Cloud metadata IP destinations.
- Localhost destinations outside permitted development mode.

It also validates DNS resolution to detect hostnames resolving to private addresses.

### 3. Request Limits

| Protection | Configuration |
|---|---|
| Request timeout | 10 seconds |
| Request body limit | 1 MB |
| Response body limit | 1 MB |
| Redirects | Disabled |

### 4. Sensitive Data Redaction

Sensitive headers are masked before storing execution snapshots and assertion results.

Headers include:

- Authorization
- Cookie
- Set-Cookie

The application also redacts sensitive information in stored request URL representations.

### 5. Declarative Assertions

The validation engine uses predefined assertion types instead of arbitrary Python execution.

### 6. Background Task Reliability

- Bounded network retries.
- Exponential backoff.
- Maximum retry count.
- Database-level duplicate-dispatch protection for schedules.

### Security Review

The repository includes an additional document:

```text
SECURITY_REVIEW.md
```

It should be reviewed before deploying the application publicly.

### Production Requirements

The default settings are for local development.

Before production deployment:

- Set `DJANGO_DEBUG=False`.
- Configure a strong Django secret key.
- Configure production `ALLOWED_HOSTS`.
- Use HTTPS.
- Configure a production database.
- Secure Redis access.
- Protect environment variables.
- Review outbound network restrictions.
- Monitor Celery workers.
- Configure backups.

---

# 🧪 Testing

TestPilot includes automated tests across its application modules.

## 1. Django System Check

```powershell
python manage.py check
```

## 2. Run the Full Test Suite

```powershell
python manage.py test
```

## 3. Run Individual Application Tests

```powershell
python manage.py test workspaces
python manage.py test api_requests
python manage.py test request_collections
python manage.py test test_cases
python manage.py test runs
```

## 4. Run Phase 8–10 Tests

```powershell
python manage.py test runs.test_p08 runs.test_p09 runs.test_p10
```

These tests cover later execution, reporting, automation and extension functionality.

### Synchronous Celery Testing

For tests that should execute Celery tasks synchronously:

```powershell
$env:CELERY_TASK_ALWAYS_EAGER = "True"

python manage.py test

Remove-Item Env:CELERY_TASK_ALWAYS_EAGER
```

This avoids requiring a running Redis worker for eager-mode test execution.

---

# 🔄 Continuous Integration

TestPilot includes a GitHub Actions workflow:

```text
.github/workflows/ci.yml
```

The workflow runs on pushes and pull requests targeting:

- `master`
- `main`

### CI Pipeline

```text
GitHub Push / Pull Request
          |
          v
     GitHub Actions
          |
          v
     Python 3.12
          |
          v
     Install Dependencies
          |
          v
     Django Test Suite
          |
          v
      CI Result
```

The automated workflow:

1. Checks out the repository.
2. Sets up Python 3.12.
3. Installs `requirements.txt`.
4. Enables synchronous Celery task execution.
5. Runs the Django test suite.

---

# 🧰 Management Commands

TestPilot includes a management command for running a collection from the command line.

### Run a Collection

```powershell
python manage.py run_collection --help
```

The command supports CI-oriented collection execution without requiring a browser interaction.

Check the command help for the exact available arguments.

This makes it possible to integrate API collections into external development and automation workflows.

---

# ⚠️ Current Limitations

TestPilot is a Version 1 learning-built platform.

Current scope limitations include:

- No unrestricted Python scripting inside assertions.
- Smoke testing is sequential and bounded to 1–10 iterations.
- It is not a distributed load-testing system.
- SQLite is the default local database.
- Redis is required for actual asynchronous Celery execution.
- Production scheduling requires an external periodic task trigger.
- API execution is limited by configured timeout and response-size limits.
- OpenAPI import supports the implemented JSON import workflow rather than every possible OpenAPI feature.

---

# 🗺️ Future Improvements

Potential future enhancements:

- Additional authentication helpers.
- More assertion operators.
- Advanced JSONPath support.
- Richer environment management.
- Better API execution visualizations.
- Enhanced collection reporting.
- Scheduled execution monitoring.
- Additional OpenAPI import coverage.
- Distributed performance testing.
- PostgreSQL production integration.
- End-to-end browser testing.

These are possible future improvements, not claims about currently implemented functionality.

---

# 👨‍💻 Developer

<div align="center">

## Rhutik Bhoir

Backend Developer | Python & Django

Interested in backend engineering, API architecture, automation, HTTP fundamentals and building practical software systems.

<br>

[![GitHub](https://img.shields.io/badge/GitHub-rhutik123-181717?style=for-the-badge&logo=github)](https://github.com/rhutik123)

[![Repository](https://img.shields.io/badge/Repository-TestPilot-blue?style=for-the-badge&logo=github)](https://github.com/rhutik123/TestPilot)

</div>

---

<div align="center">

### TestPilot

**Make API testing repeatable, reliable and observable.**

Built with Python, Django, HTTPX, Celery and Redis.

</div>
