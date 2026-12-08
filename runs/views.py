from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, render

from .models import Run

@login_required
def run_history(request):
    runs = Run.objects.filter(
        api_request__workspace__owner = request.user
    ).select_related(
        "api_request",
        "api_request__workspace"
    )

    return render(
        request,
        "runs/run_history.html",
        {"runs":runs}
    )


@login_required
def run_detail(request, run_id):
    run = get_object_or_404(
        Run.objects.select_related(
            "api_request",
            "api_request__workspace"
        ),
        pk=run_id,
        api_request__workspace__owner=request.user
    )

    return render(
        request,
        "runs/run_detail.html",
        {"run": run}
    )
