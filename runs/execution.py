
import time
import httpx

from api_requests.services import execute_request
from test_cases.services import evaluate_assertion

from types import SimpleNamespace
from .models import Run
from .services import (
    save_run,
    save_assertion_result,
    redact_sensitive_values,
    redact_url,
)
from .variables import apply_extraction_rules, substitute_value, substitute_variables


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


def execute_collection(collection, environment=None, stop_on_failure=True, client=None):
    """
    Execute all requests in a collection sequentially, supporting environment
    variables, chained variable extraction, and stop/continue failure policies.
    """
    runtime_vars = dict(environment.variables) if environment and environment.variables else {}
    items = collection.collection_items.select_related("api_request").order_by("position", "id")

    steps = []
    stopped = False
    passed_steps = 0
    failed_steps = 0
    skipped_steps = 0

    for item in items:
        if stopped:
            skipped_steps += 1
            steps.append({
                "api_request": item.api_request,
                "status": "skipped",
                "run": None,
            })
            continue

        run = execute_and_save(item.api_request, client=client, variables=runtime_vars)
        has_network_error = run.status_code is None
        has_failed_assertions = run.total_assertions > 0 and not run.assertions_passed
        step_failed = has_network_error or has_failed_assertions

        if step_failed:
            failed_steps += 1
            step_status = "error" if has_network_error else "failed"
            if stop_on_failure:
                stopped = True
        else:
            passed_steps += 1
            step_status = "passed"
            if item.extraction_rules:
                apply_extraction_rules(run.response_body, item.extraction_rules, runtime_vars)

        steps.append({
            "api_request": item.api_request,
            "status": step_status,
            "run": run,
        })

    overall_status = "failed" if failed_steps > 0 else "passed"
    return {
        "collection": collection,
        "status": overall_status,
        "total_steps": len(steps),
        "executed_steps": passed_steps + failed_steps,
        "passed_steps": passed_steps,
        "failed_steps": failed_steps,
        "skipped_steps": skipped_steps,
        "steps": steps,
    }


def _resolve_request_with_variables(api_request, variables):
    """Return an in-memory request proxy with {{var}} placeholders substituted."""
    if not variables:
        return api_request
    return SimpleNamespace(
        id=api_request.id,
        name=api_request.name,
        method=api_request.method,
        url=substitute_variables(api_request.url, variables),
        headers=substitute_value(api_request.headers, variables),
        query_params=substitute_value(api_request.query_params, variables),
        body_type=api_request.body_type,
        body=substitute_value(api_request.body, variables),
        timeout_seconds=getattr(api_request, "timeout_seconds", 10),
        workspace=api_request.workspace,
        test_cases=api_request.test_cases,
    )


def execute_and_save(api_request, client=None, variables=None):
    """
    Execute an API request, save its Run, evaluate associated assertions,
    and preserve network and validation failures.
    """
    resolved_request = _resolve_request_with_variables(api_request, variables)

    start_time = time.perf_counter()

    try:
        response = execute_request(
            resolved_request,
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


def execute_collection(collection, environment=None, stop_on_failure=True, client=None):
    """
    Execute all requests in a collection sequentially, supporting environment
    variables, chained variable extraction, and stop/continue failure policies.
    """
    runtime_vars = dict(environment.variables) if environment and environment.variables else {}
    items = collection.collection_items.select_related("api_request").order_by("position", "id")

    steps = []
    stopped = False
    passed_steps = 0
    failed_steps = 0
    skipped_steps = 0

    for item in items:
        if stopped:
            skipped_steps += 1
            steps.append({
                "api_request": item.api_request,
                "status": "skipped",
                "run": None,
            })
            continue

        run = execute_and_save(item.api_request, client=client, variables=runtime_vars)
        has_network_error = run.status_code is None
        has_failed_assertions = run.total_assertions > 0 and not run.assertions_passed
        step_failed = has_network_error or has_failed_assertions

        if step_failed:
            failed_steps += 1
            step_status = "error" if has_network_error else "failed"
            if stop_on_failure:
                stopped = True
        else:
            passed_steps += 1
            step_status = "passed"
            if item.extraction_rules:
                apply_extraction_rules(run.response_body, item.extraction_rules, runtime_vars)

        steps.append({
            "api_request": item.api_request,
            "status": step_status,
            "run": run,
        })

    overall_status = "failed" if failed_steps > 0 else "passed"
    return {
        "collection": collection,
        "status": overall_status,
        "total_steps": len(steps),
        "executed_steps": passed_steps + failed_steps,
        "passed_steps": passed_steps,
        "failed_steps": failed_steps,
        "skipped_steps": skipped_steps,
        "steps": steps,
    }
