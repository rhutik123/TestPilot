# TestPilot Security & Reliability Review (P09-05)

| Area | Control Implemented | Status |
|---|---|---|
| **Authentication & Ownership** | All views use `@login_required` and filter querysets by `workspace__owner=request.user` (404 on cross-user access). | Verified |
| **SSRF Protection** | Outbound HTTP requests validate against `TESTPILOT_ALLOWED_API_HOSTS` and block loopback/private/metadata IPs. | Verified |
| **Secret Redaction** | Sensitive headers (`Authorization`, `Cookie`, `Set-Cookie`) are masked in UI/logs; `.env` is excluded in `.gitignore`. | Verified |
| **Declarative Assertions** | Assertions use allowlisted operators only; no arbitrary Python/JS execution. | Verified |
| **Task Retries & Locking** | Celery retries only transient network errors (`httpx.RequestError`, `TimeoutError`, `ConnectionError`) with exponential backoff; schedules use `select_for_update()` + `is_dispatching`. | Verified |
