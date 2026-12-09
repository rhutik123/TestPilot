from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, render

from .models import CollectionRun, Run
from .reporting import (
    compare_collection_runs,
    compute_analytics,
    filter_collection_runs,
)


@login_required
def run_history(request):
    runs = Run.objects.filter(
        api_request__workspace__owner=request.user
    ).select_related(
        "api_request",
        "api_request__workspace",
    )

    collection_runs = filter_collection_runs(
        request.user,
        collection_id=request.GET.get("collection"),
        status=request.GET.get("status"),
        environment_id=request.GET.get("environment"),
        date_from=request.GET.get("date_from"),
        date_to=request.GET.get("date_to"),
    )

    return render(
        request,
        "runs/run_history.html",
        {"runs": runs, "collection_runs": collection_runs},
    )


@login_required
def run_detail(request, run_id):
    run = get_object_or_404(
        Run.objects.select_related(
            "api_request",
            "api_request__workspace",
        ),
        pk=run_id,
        api_request__workspace__owner=request.user,
    )

    return render(
        request,
        "runs/run_detail.html",
        {"run": run},
    )


@login_required
def analytics_dashboard(request):
    metrics = compute_analytics(request.user)
    return render(request, "runs/analytics.html", {"metrics": metrics})


@login_required
def compare_runs(request, run_id, other_id):
    current_run = get_object_or_404(
        CollectionRun,
        pk=run_id,
        collection__workspace__owner=request.user,
    )
    previous_run = get_object_or_404(
        CollectionRun,
        pk=other_id,
        collection__workspace__owner=request.user,
    )
    comparison = compare_collection_runs(current_run, previous_run)
    return render(
        request,
        "runs/compare.html",
        {
            "current_run": current_run,
            "previous_run": previous_run,
            "comparison": comparison,
        },
    )
