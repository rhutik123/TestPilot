
import httpx
import ipaddress
import socket

from urllib.parse import urlparse

from django.conf import settings


# Maximum outgoing request body: 1 MB.
MAX_REQUEST_BODY_BYTES = 1 * 1024 * 1024

# Maximum downloaded response body: 1 MB.
MAX_RESPONSE_BYTES = 1 * 1024 * 1024

REQUEST_TIMEOUT = 10.0


def validate_url(url):
    """
    Validate a URL before making an outbound HTTP request.
    Only public HTTP and HTTPS destinations are allowed.
    """

    parsed_url = urlparse(url)

    if parsed_url.scheme not in ("http", "https"):
        raise ValueError("Only HTTP and HTTPS URLs are allowed.")

    hostname = parsed_url.hostname

    if not hostname:
        raise ValueError("URL must contain a valid hostname.")

    hostname = hostname.rstrip(".").lower()

    is_local_dev = settings.DEBUG and hostname in {"127.0.0.1", "localhost"}

    if not is_local_dev and (hostname == "localhost" or hostname.endswith(".localhost")):
        raise ValueError("Requests to localhost are not allowed.")

    if parsed_url.username or parsed_url.password:
        raise ValueError("URLs containing credentials are not allowed.")

    try:
        port = parsed_url.port
    except ValueError:
        raise ValueError("URL contains an invalid port.")

    if port is None:
        port = 443 if parsed_url.scheme == "https" else 80

    try:
        ip = ipaddress.ip_address(hostname)
    except ValueError:
        ip = None

    if ip is not None:
        if not ip.is_global and not (settings.DEBUG and ip.is_loopback):
            raise ValueError(
                "Requests to private or reserved IP addresses are not allowed."
            )
        return

    try:
        addresses = socket.getaddrinfo(
            hostname,
            port,
            type=socket.SOCK_STREAM,
        )
    except socket.gaierror:
        raise ValueError("Hostname could not be resolved.")

    if not addresses:
        raise ValueError("Hostname did not resolve to an IP address.")

    for address in addresses:
        resolved_ip = ipaddress.ip_address(address[4][0])

        if not resolved_ip.is_global:
            raise ValueError(
                "Hostname resolves to a private or reserved IP address."
            )


def execute_request(api_request, client=None):
    """
    Execute a saved API request.

    Stream the response and stop reading when the response size limit
    is reached.
    """

    validate_url(api_request.url)

    body = (
        api_request.body
        if api_request.body_type != "none"
        else None
    )

    # Check outgoing request body size before sending.
    if body is not None:
        body_size = len(body.encode("utf-8"))

        if body_size > MAX_REQUEST_BODY_BYTES:
            raise ValueError(
                "Request body exceeds the maximum allowed size of 1 MB."
            )

    request_data = {
        "method": api_request.method,
        "url": api_request.url,
        "headers": api_request.headers,
        "params": api_request.query_params,
        "content": body,
    }

    # Use an injected client when supplied (useful for testing).
    if client is not None:
        active_client = client
        should_close_client = False
    else:
        active_client = httpx.Client(
            timeout=REQUEST_TIMEOUT,
            follow_redirects=False,
        )
        should_close_client = True

    headers = dict(api_request.headers or {})
    headers.setdefault("Accept-Encoding", "gzip, deflate")

    try:
        # Build the request with a fixed timeout.
        request = active_client.build_request(
            **request_data,
            timeout=REQUEST_TIMEOUT,
        )

        # Send in streaming mode instead of buffering the full response.
        response = active_client.send(
            request,
            stream=True,
            follow_redirects=False,
        )

        response_chunks = []
        total_bytes = 0
        truncated = False

        iterator = response.iter_bytes(chunk_size=64 * 1024)

        try:
            for chunk in iterator:
                remaining = MAX_RESPONSE_BYTES - total_bytes

                if len(chunk) > remaining:
                    response_chunks.append(chunk[:remaining])
                    total_bytes += remaining
                    truncated = True
                    break

                response_chunks.append(chunk)
                total_bytes += len(chunk)

                if total_bytes >= MAX_RESPONSE_BYTES:
                    # Check whether another chunk exists.
                    try:
                        next(iterator)
                        truncated = True
                    except StopIteration:
                        pass

                    break

        finally:
            response.close()

        # Strip content-encoding because response_chunks are already decompressed.
        clean_headers = httpx.Headers(
            [(k, v) for k, v in response.headers.multi_items() if k.lower() != "content-encoding"]
        )

        # Return a normal, already-loaded HTTPX response containing
        # only the bytes we decided to keep.
        return httpx.Response(
            status_code=response.status_code,
            headers=clean_headers,
            content=b"".join(response_chunks),
            request=request,
            extensions={
                "testpilot_truncated": truncated,
            },
        )

    finally:
        if should_close_client:
            active_client.close()
