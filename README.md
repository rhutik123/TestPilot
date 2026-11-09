# TestPilot

TestPilot is a Django-based API testing platform designed to help users create, manage, execute, and inspect API requests.

The project is being developed as a learning project, with a focus on understanding Django, REST APIs, HTTP communication, database relationships, testing, and secure request execution.

## Current Features

- User authentication using Django's built-in authentication system.
- Workspace creation and management.
- Workspace-based ownership and access control.
- Create, view, and edit API requests.
- Configure HTTP methods, URLs, headers, query parameters, and request bodies.
- Execute API requests using HTTPX.
- Inspect response status codes, headers, response bodies, and response times.
- Store request execution history.
- Handle network errors and unsuccessful HTTP responses.
- Redact common sensitive values from saved request data and response headers.
- Limit request and response body sizes.
- Display a warning when a response is truncated.

## Technology Stack

- Python
- Django
- PostgreSQL (planned for the TestPilot database setup)
- HTTPX
- Bootstrap 5
- HTML and CSS

## Project Structure

```text
TestPilot/
├── config/
├── workspaces/
├── api_requests/
├── request_collections/
├── runs/
├── templates/
├── manage.py
└── requirements.txt
```

### Django Apps

| App | Responsibility |
|---|---|
| `workspaces` | Workspace management and ownership |
| `api_requests` | API request configuration and execution views |
| `request_collections` | Organizing requests into collections |
| `runs` | Execution history and response storage |

## Running the Project

Clone the repository:

```bash
git clone https://github.com/rhutik123/TestPilot.git
cd TestPilot
```

Create and activate a virtual environment:

```bash
python -m venv .venv
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Apply migrations:

```bash
python manage.py migrate
```

Create a superuser:

```bash
python manage.py createsuperuser
```

Start the development server:

```bash
python manage.py runserver
```

Open the local development address:

```text
http://127.0.0.1:8000/
```

Database configuration may need to be adjusted for your local environment.

## TestTarget Integration

TestPilot currently uses a separate Django REST Framework project called **TestTarget** as a controlled API for development and integration testing.

TestTarget provides product endpoints that allow TestPilot to execute requests and inspect real API responses.

The two projects are maintained in separate repositories.

## Security Considerations

API execution involves sending HTTP requests to external destinations, so destination validation and resource limits are important.

Current development safeguards include:

- Only explicitly approved hosts are allowed by the execution view.
- HTTPS is required.
- Only the standard HTTPS port is accepted.
- Redirects are not followed.
- Localhost and private or reserved IP destinations are rejected by URL validation.
- Request and response body sizes are limited.
- Network requests have a timeout.
- Common sensitive header and query parameter values are redacted before saving execution history.

**Security limitations:** DNS rebinding protection is not fully solved. The current implementation is intended for controlled development and testing, not unrestricted production use. A properly configured outbound proxy with destination validation will be needed before unrestricted API execution is introduced.

### Remaining Security Limitations

DNS rebinding protection is not fully implemented. URL validation and the actual network connection may perform separate DNS resolutions. The current explicit hostname allowlist provides a restricted development boundary but does not guarantee connection-level destination validation.

Before allowing unrestricted external API execution, TestPilot will require a controlled outbound proxy that validates resolved destinations and ensures connections cannot reach private, loopback, link-local, reserved, or cloud metadata addresses.

## Development Status

TestPilot is being developed incrementally.

Implemented areas include the project foundation, authentication, workspaces, request configuration, HTTP execution, response capture, and execution history.

Further work includes strengthening outbound request security, reviewing test coverage, and developing additional API testing capabilities such as assertions and environment management.

## Scope

TestPilot is intended to be a practical API testing platform. It is not intended to be a complete replacement for Postman or a high-volume load-testing tool.