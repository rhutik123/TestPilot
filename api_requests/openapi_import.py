import json

from api_requests.models import APIRequest

SUPPORTED_METHODS = {"GET", "POST", "PUT", "PATCH", "DELETE"}


def import_openapi_spec(workspace, spec_data, base_url=None):
    """Parse an OpenAPI 3.x dict or JSON string and create draft APIRequest records."""
    if isinstance(spec_data, str):
        spec_data = json.loads(spec_data)

    if not isinstance(spec_data, dict) or "paths" not in spec_data:
        raise ValueError("Invalid OpenAPI specification: missing 'paths'.")

    servers = spec_data.get("servers") or []
    resolved_base = (base_url or (servers[0].get("url") if servers else "") or "").rstrip("/")
    if not resolved_base:
        raise ValueError("A base_url or OpenAPI 'servers[0].url' is required.")

    created_requests = []
    for path, path_item in spec_data.get("paths", {}).items():
        if not isinstance(path_item, dict):
            continue
        for method, operation in path_item.items():
            upper_method = method.upper()
            if upper_method not in SUPPORTED_METHODS or not isinstance(operation, dict):
                continue

            name = operation.get("summary") or operation.get("operationId") or f"{upper_method} {path}"
            req = APIRequest.objects.create(
                workspace=workspace,
                name=name[:100],
                method=upper_method,
                url=f"{resolved_base}{path}",
                body_type="json" if upper_method in {"POST", "PUT", "PATCH"} else "none",
            )
            created_requests.append(req)

    return created_requests
