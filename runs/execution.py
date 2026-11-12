
import time
import httpx

from api_requests.services import execute_request
from test_cases.services import evaluate_assertion

from .models import Run
from .services import (
    save_run,
    save_assertion_result,
    redact_sensitive_values,
    redact_url,
)


def evaluate_and_save_assertions(run, api_request, response, response_time_ms):
    """
    Evaluate all assertions belonging to the API request's test cases
    and save their individual results.
    """

    test_cases = api_request.test_cases.prefetch_related(
        "assertions"
    ).all()

    for test_case in test_cases:
        for assertion in test_case.assertions.all():

            try:
                evaluation = evaluate_assertion(
                    assertion=assertion,
                    response=response,
                    response_time_ms=response_time_ms,
                )

            except ValueError as error:
                evaluation = {
                    "passed": False,
                    "expected_value": assertion.expected_value,
                    "actual_value": None,
                    "message": f"Assertion could not be evaluated: {error}",
                }

            save_assertion_result(
                run=run,
                assertion=assertion,
                evaluation=evaluation,
            )

    return run


def execute_and_save(api_request, client=None):
    """
    Execute an API request, save its Run, evaluate associated assertions,
    and preserve network and validation failures.
    """

    start_time = time.perf_counter()

    try:
        response = execute_request(
            api_request,
            client=client,
        )

    except httpx.RequestError as error:
        error_message = f"Network error: {type(error).__name__}"

    except ValueError as error:
        error_message = f"Request rejected: {error}"

    else:
        end_time = time.perf_counter()
        response_time_ms = (end_time - start_time) * 1000

        run = save_run(
            api_request=api_request,
            response=response,
            response_time_ms=response_time_ms,
        )

        return evaluate_and_save_assertions(
            run=run,
            api_request=api_request,
            response=response,
            response_time_ms=response_time_ms,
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
