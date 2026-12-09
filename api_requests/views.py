from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from workspaces.models import Workspace
from .forms import APIRequestForm
from .models import APIRequest
from django.conf import settings
from django.http import HttpResponseForbidden
from django.views.decorators.http import require_POST
from urllib.parse import urlparse
from runs.execution import execute_and_save

@login_required
def api_request_list(request, workspace_id):
    workspace = get_object_or_404(
        Workspace,
        pk=workspace_id,
        owner=request.user
    )

    api_requests = APIRequest.objects.filter(workspace=workspace)

    return render(
        request,
        "api_requests/request_list.html",
        {
            "workspace": workspace,
            "api_requests": api_requests,
        }
    )


@login_required
def api_request_create(request, workspace_id):
    workspace = get_object_or_404(
        Workspace,
        pk=workspace_id,
        owner=request.user
    )

    if request.method == "POST":
        form = APIRequestForm(request.POST)

        if form.is_valid():
            api_request = form.save(commit=False)
            api_request.workspace = workspace
            api_request.save()

            return redirect(
                "api-request-list",
                workspace_id=workspace.id
            )
    else:
        form = APIRequestForm()

    return render(
        request,
        "api_requests/request_form.html",
        {
            "form": form,
            "workspace": workspace,
        }
    )

@login_required
def api_request_edit(request, workspace_id, request_id):
    workspace = get_object_or_404(
        Workspace,
        pk=workspace_id,
        owner=request.user
    )

    api_request = get_object_or_404(
        APIRequest,
        pk=request_id,
        workspace = workspace
    )

    if request.method == "POST":
        form = APIRequestForm(request.POST, instance=api_request)

        if form.is_valid():
            form.save()

            return redirect("api-request-list", workspace_id=workspace_id)

    else:
        form = APIRequestForm(instance=api_request)

    return render(request, "api_requests/request_form.html",{"form":form, "workspace":workspace, "api_request":api_request})

@login_required
@require_POST
def api_request_execute(request, workspace_id, request_id):
    workspace = get_object_or_404(
        Workspace,
        pk=workspace_id,
        owner=request.user
    )

    api_request = get_object_or_404(
        APIRequest,
        pk=request_id,
        workspace=workspace
    )

    parsed_url = urlparse(api_request.url)

    hostname = (parsed_url.hostname or "").rstrip(".").lower()

    allowed_hosts = {
        host.rstrip(".").lower()
        for host in getattr(
            settings,
            "TESTPILOT_ALLOWED_API_HOSTS",
            set()
        )
    }

    try:
        port = parsed_url.port
    except ValueError:
        return HttpResponseForbidden("Invalid destination port.")

    is_local_dev = settings.DEBUG and parsed_url.hostname in {"127.0.0.1", "localhost"}

    # Only allow HTTPS (except explicit local dev targets when DEBUG=True).
    if not is_local_dev and parsed_url.scheme.lower() != "https":
        return HttpResponseForbidden(
            "Only HTTPS destinations are allowed."
        )

    # Only allow the standard HTTPS port (except explicit local dev targets).
    if not is_local_dev and port not in (None, 443):
        return HttpResponseForbidden(
            "Requests to this port are not allowed."
        )

    # In production (DEBUG=False), only allow explicitly approved hosts.
    # In local dev (DEBUG=True), allow any public HTTPS host (SSRF IP checks still run in services.py).
    if not settings.DEBUG and hostname not in allowed_hosts:
        return HttpResponseForbidden(
            "Requests to this destination are not allowed."
        )

    run = execute_and_save(api_request)

    return redirect(
        "run-detail",
        run_id=run.id
    )


@login_required
def api_request_import_openapi(request, workspace_id):
    from api_requests.openapi_import import import_openapi_spec

    workspace = get_object_or_404(Workspace, pk=workspace_id, owner=request.user)
    error = None
    if request.method == "POST":
        spec_json = request.POST.get("spec_json", "")
        base_url = request.POST.get("base_url", "").strip() or None
        try:
            import_openapi_spec(workspace, spec_json, base_url=base_url)
            return redirect("api-request-list", workspace_id=workspace.id)
        except Exception as exc:
            error = str(exc)

    return render(
        request,
        "api_requests/import_openapi.html",
        {"workspace": workspace, "error": error},
    )


@login_required
def api_request_smoke_test(request, workspace_id, request_id):
    from runs.smoke import run_performance_smoke_test

    workspace = get_object_or_404(Workspace, pk=workspace_id, owner=request.user)
    api_request = get_object_or_404(APIRequest, pk=request_id, workspace=workspace)
    result = None
    error = None
    if request.method == "POST":
        try:
            iterations = int(request.POST.get("iterations", 5))
            result = run_performance_smoke_test(api_request, iterations=iterations)
        except Exception as exc:
            error = str(exc)

    return render(
        request,
        "api_requests/smoke_test.html",
        {
            "workspace": workspace,
            "api_request": api_request,
            "result": result,
            "error": error,
        },
    )
