<div align="center">

# 🚀 TestPilot

### Your API testing workflow, under control.

**A Django-powered API testing platform for creating requests, executing them, and inspecting response results — all in one workspace.**

[![Python](https://img.shields.io/badge/Python-3.15-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Django](https://img.shields.io/badge/Django-6.1-092E20?style=for-the-badge&logo=django&logoColor=white)](https://www.djangoproject.com/)
[![HTTPX](https://img.shields.io/badge/HTTPX-HTTP%20Client-5A45FF?style=for-the-badge)](https://www.python-httpx.org/)
[![Status](https://img.shields.io/badge/Project-Portfolio%20Project-2EA44F?style=for-the-badge)](#)

<br>

**Test APIs. Inspect responses. Keep your testing organized.**

</div>

---

## 📌 Overview

TestPilot is an API testing platform built with **Python and Django**. It provides a structured workspace for configuring HTTP requests, sending them to an API, and reviewing the results of each execution.

Instead of repeatedly assembling requests manually or switching between tools, TestPilot brings request configuration and execution history together in one place.

The application is designed around a simple workflow:

1. Create a workspace for a project.
2. Configure an API request.
3. Execute the request against a target API.
4. Inspect the HTTP status, response time, headers, and response body.
5. Keep a record of previous executions for later review.

TestPilot is being developed as a practical developer tool, with an emphasis on clean backend architecture, reusable services, data relationships, and automated testing.

## ✨ Core Features

### 🗂️ Workspace Management
- Organize API requests by workspace.
- Keep requests associated with the project they belong to.
- Maintain a structured environment for managing API testing work.

### 🔧 HTTP Request Configuration
- Configure requests using common HTTP methods:
  - `GET`
  - `POST`
  - `PUT`
  - `PATCH`
  - `DELETE`
- Set request URLs.
- Add custom request headers.
- Configure query parameters.
- Provide JSON request bodies where applicable.

### ⚡ Request Execution
- Execute HTTP requests using **HTTPX**.
- Handle different HTTP methods through a reusable request execution service.
- Capture response information for inspection.
- Use a configurable request timeout to avoid indefinitely hanging requests.

### 📊 Response Inspection
Review important response information, including:

| Response detail | Description |
|---|---|
| Status code | HTTP response status returned by the target API |
| Response time | Time taken to execute the request |
| Response headers | Headers returned by the server |
| Response body | Response content returned by the API |

### 🕘 Execution History
- Save API execution results.
- Preserve a snapshot of the request configuration used for each run.
- Keep response details associated with their execution.
- Retain historical runs even when the original API request is removed.

### 🔐 Authentication Foundation
- User authentication.
- Protected application views.
- Workspace-based organization of user activity.

---

## 🧰 Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Django | Backend web framework |
| Django ORM | Database models and relationships |
| HTTPX | HTTP request execution |
| SQLite | Development database |
| HTML / CSS / Bootstrap | Server-rendered application interface |
| Git & GitHub | Version control and source management |
| Django Test Framework | Automated application and service tests |

---

## 🏗️ Application Architecture

TestPilot separates request configuration, execution, and execution history into dedicated parts of the application.

```mermaid
flowchart TD
    A[User] --> B[Django Application]
    B --> C[Authentication]
    B --> D[Workspace Management]
    D --> E[API Request Configuration]
    E --> F[Request Execution Service]
    F --> G[HTTPX Client]
    G --> H[External Target API]
    H --> I[HTTP Response]
    I --> J[Run Service]
    J --> K[(Database)]
    K --> L[Execution History]
    L --> M[Response Inspection]
```

### Request execution lifecycle

1. A user creates or selects an API request.
2. TestPilot passes the configured request to the execution service.
3. HTTPX sends the request to the target API.
4. The application measures the execution duration.
5. The response details are collected.
6. A run record stores the request snapshot and response information.
7. The user can review the execution result.

This separation keeps HTTP communication out of the views and makes the execution logic easier to test and maintain.

---

## 🗃️ Data Model

The core data model is designed around workspaces, configurable API requests, and individual execution records.

```mermaid
erDiagram
    USER ||--o{ WORKSPACE : owns
    WORKSPACE ||--o{ API_REQUEST : contains
    API_REQUEST ||--o{ RUN : produces

    WORKSPACE {
        int id
        string name
    }

    API_REQUEST {
        int id
        string name
        string method
        string url
        json headers
        json query_params
        json body
        datetime created_at
        datetime updated_at
    }

    RUN {
        int id
        json request_snapshot
        int status_code
        float response_time_ms
        json response_headers
        text response_body
        datetime created_at
    }
```

### Main models

**Workspace**

Groups API requests under a project or testing environment.

**APIRequest**

Stores the request configuration, including its workspace, name, HTTP method, URL, headers, query parameters, and body.

**Run**

Stores the result of an execution. The request snapshot preserves the configuration used at execution time, while response fields capture the returned status code, timing, headers, and body.

---

## 🧪 Testing Strategy

TestPilot's own backend is tested using Django's testing framework and HTTPX's mocking capabilities.

The testing approach covers:

- Request execution service behaviour.
- Successful HTTP responses.
- Response data handling.
- Execution timing.
- Run creation and persistence.
- Error and edge-case handling.

HTTPX `MockTransport` can simulate API responses without depending on a live external server. This makes service tests repeatable and helps isolate application logic from network behaviour.

Run the test suite:

```bash
python manage.py test
```

---

## 🚀 Getting Started

Follow these steps to run TestPilot locally.

### Prerequisites

- Python 3.12 or later
- Git
- pip
- A terminal or code editor

> Use the Python version supported by your installed dependencies and project environment.

### 1. Clone the repository

```bash
git clone https://github.com/rhutik123/TestPilot.git
cd TestPilot
```

### 2. Create a virtual environment

**Windows**

```bash
python -m venv venv
venv\Scripts\activate
```

** macOS / Linux**

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

If the repository includes a `requirements.txt` file:

```bash
pip install -r requirements.txt
```

Otherwise, install the dependencies specified by the project's dependency configuration.

### 4. Apply database migrations

```bash
python manage.py migrate
```

### 5. Create an administrator account

```bash
python manage.py createsuperuser
```

### 6. Start the development server

```bash
python manage.py runserver
```

Open the application at:

```text
http://127.0.0.1:8000/
```

> **Configuration note:** Keep secrets and environment-specific settings outside version control. Never commit real credentials, secret keys, or production database passwords.

---

## 🔄 Example Workflow

A typical API testing session in TestPilot looks like this:

| Step | Action | Result |
|---|---|---|
| 01 | Create a workspace | A dedicated place for API requests |
| 02 | Add an API request | Request configuration is saved |
| 03 | Select an HTTP method | The request method is defined |
| 04 | Configure URL, headers and body | Request is ready to execute |
| 05 | Execute the request | HTTPX sends it to the target API |
| 06 | Inspect the response | Status, timing, headers and body are available |
| 07 | Review run history | Previous execution details can be revisited |

### Example target API

TestPilot was developed alongside a separate project called **TestTarget**, a Django REST Framework API that acts as a controlled API under test.

Keeping the projects separate provides a useful development setup:

- **TestPilot:** The API testing application.
- **TestTarget:** The API used to verify request execution and response handling.

This separation also makes it possible to use TestPilot against other accessible HTTP APIs.

---

## 📁 Project Organization

The application follows a Django app-based structure. The exact directory layout may evolve as the project grows.

```text
TestPilot/
│
├── manage.py
│
├── config/                 # Django project configuration
│
├── apps/
│   ├── workspaces/         # Workspace management
│   ├── api_requests/       # API request configuration
│   └── runs/               # Execution history and results
│
├── templates/              # Django templates
├── static/                 # CSS, JavaScript and static assets
│
├── requirements.txt
├── .gitignore
└── README.md
```

---

## 🔭 Future Scope

TestPilot is designed with room to grow beyond basic request execution.

Potential enhancements include:

- **Collections:** Group related API requests and execute them together.
- **Environment variables:** Manage development, staging, and production configurations.
- **Automated assertions:** Validate status codes, response fields, headers, and JSON values.
- **Test suites:** Create reusable collections of automated test cases.
- **Data-driven testing:** Run requests against multiple sets of input data.
- **Authentication helpers:** Support common API authentication methods.
- **Response comparison:** Compare results across multiple executions.
- **Reporting:** Generate downloadable execution reports.
- **PostgreSQL support:** Use PostgreSQL for a more production-oriented database setup.
- **Docker support:** Simplify application setup and deployment.
- **CI/CD integration:** Run API test suites as part of an automated pipeline.
- **AI-assisted testing:** Explore generating test scenarios and assertions with AI, while keeping execution results verifiable.

---

## 🎯 Engineering Focus

TestPilot is more than a CRUD application. It is a hands-on project for applying practical backend engineering concepts:

- Designing relational database models.
- Working with Django ORM and migrations.
- Separating views, forms, and business logic into maintainable components.
- Building reusable service layers.
- Handling HTTP requests and responses.
- Measuring request execution time.
- Preserving historical execution data.
- Writing isolated tests using mocks.
- Using Git and GitHub to manage development.

---

## 👨‍💻 Developer

**Rhutik Bhoir**

Python & Django Developer | Backend Development | API Testing

- GitHub: [@rhutik123](https://github.com/rhutik123)
- Project: [TestPilot](https://github.com/rhutik123/TestPilot)
- Companion API: [TestTarget](https://github.com/rhutik123/TestTarget)

---

<div align="center">

### Built to make API testing more organized, repeatable, and developer-friendly.

**TestPilot — Build. Execute. Inspect. Improve.**

</div>
