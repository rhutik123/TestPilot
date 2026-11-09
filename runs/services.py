
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from .models import Run


SENSITIVE_KEYS = {
    "authorization",
    "proxy_authorization",
    "cookie",
    "set_cookie",
    "x_api_key",
    "api_key",
    "apikey",
    "access_token",
    "refresh_token",
    "token",
    "password",
    "secret",
    "client_secret",
}


def is_sensitive_key(key):
    """Check whether a dictionary key contains a sensitive field name."""
    normalized_key = str(key).lower().replace("-", "_")
    return normalized_key in SENSITIVE_KEYS


def redact_sensitive_values(data):
    """
    Recursively redact sensitive values in dictionaries and lists.
    """

    if isinstance(data, dict):
        return {
            key: (
                "[REDACTED]"
                if is_sensitive_key(key)
                else redact_sensitive_values(value)
            )
            for key, value in data.items()
        }

    if isinstance(data, list):
        return [
            redact_sensitive_values(item)
            for item in data
        ]

    return data


def redact_url(url):
    """
    Redact sensitive query parameters without changing other URL parts.
    """

    parsed = urlsplit(url)

    redacted_query = [
        (
            key,
            "[REDACTED]" if is_sensitive_key(key) else value
        )
        for key, value in parse_qsl(
            parsed.query,
            keep_blank_values=True
        )
    ]

    return urlunsplit((
        parsed.scheme,
        parsed.netloc,
        parsed.path,
        urlencode(redacted_query),
        parsed.fragment,
    ))


def save_run(api_request, response, response_time_ms):
    """
    Save an API execution result to the database.
    """

    snapshot = {
        "name": api_request.name,
        "method": api_request.method,
        "url": redact_url(api_request.url),
        "headers": redact_sensitive_values(api_request.headers),
        "query_params": redact_sensitive_values(
            api_request.query_params
        ),
        "body_type": api_request.body_type,
    }

    run = Run.objects.create(
        api_request=api_request,
        request_snapshot=snapshot,
        status_code=response.status_code,
        response_time_ms=response_time_ms,
        response_headers=redact_sensitive_values(dict(response.headers)),
        response_body=response.text,
        response_truncated=response.extensions.get(
            "testpilot_truncated",
            False
        ),
    )

    return run
