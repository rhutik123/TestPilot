![TestPilot — api testing](project-banner.svg)

**Turn a sequence of API calls into a repeatable test.** TestPilot saves requests in collections, passes values between steps and records which assertions failed on each run.

[Run locally](#run-locally) · [Full guide](GUIDE.md) · [Security review](SECURITY_REVIEW.md)

## Test a workflow

Imagine a sandbox API that creates orders. Set `base_url` to a test service you control, then build a two-step collection.

| Step | Request | Check |
| --- | --- | --- |
| Create | `POST {{base_url}}/orders` | Expect HTTP 201. Save the response’s `id` as `order_id`. |
| Read back | `GET {{base_url}}/orders/{{order_id}}` | Expect HTTP 200 and check the returned order status. |

These are example endpoints on the service under test. Change the environment to run the same collection against another sandbox.

## From request to report

1. **Import** operations from an [OpenAPI document](api_requests/openapi_import.py) or compose a request in the browser.
2. **Execute** through the [HTTPX request service](api_requests/services.py), which validates the destination before sending.
3. **Evaluate** [assertions](test_cases/services.py) and inspect [saved results](runs/services.py). Use [Celery tasks](runs/tasks.py) for background runs.

## Run locally

Use Python 3.12 or later in a fresh clone. From the project root in PowerShell, create a local SQLite database and a development account.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

[Sign in locally](http://127.0.0.1:8000/accounts/login/) with the account you created. For background execution, follow the Redis and Celery instructions in the [guide](GUIDE.md). Export configuration variables in your shell because Django settings do not load `.env` automatically.

**Tests** · Run `python manage.py test` in the activated environment.
