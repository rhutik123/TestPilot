
import time
import httpx

from api_requests.services import execute_request
from .models import Run
from .services import (
    save_run,
    redact_sensitive_values,
    redact_url,
)


def execute_and_save(api_request, client=None):
    """
    Execute an API request, measure its duration,
    and save the result, including network and validation failures.
    """

    start_time = time.perf_counter()

    try:
        response = execute_request(
            api_request,
            client=client
        )

    except httpx.RequestError as error:
        error_message = f"Network error: {type(error).__name__}"

    except ValueError as error:
        error_message = f"Request rejected: {error}"

    else:
        end_time = time.perf_counter()
        response_time_ms = (end_time - start_time) * 1000

        return save_run(
            api_request=api_request,
            response=response,
            response_time_ms=response_time_ms
        )

    end_time = time.perf_counter()
    response_time_ms = (end_time - start_time) * 1000

    run = Run.objects.create(
        api_request=api_request,
        request_snapshot={
            "name": api_request.name,
            "method": api_request.method,
            "url": redact_url(api_request.url),
            "headers": redact_sensitive_values(
                api_request.headers
            ),
            "query_params": redact_sensitive_values(
                api_request.query_params
            ),
            "body_type": api_request.body_type,
        },
        status_code=None,
        response_time_ms=response_time_ms,
        response_headers={},
        response_body=error_message,
        response_truncated=False,
    )

    return run
