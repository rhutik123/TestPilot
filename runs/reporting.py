from django.db.models import Avg, Count, Q

from runs.models import CollectionRun, Run


def filter_collection_runs(
    user,
    collection_id=None,
    status=None,
    environment_id=None,
    date_from=None,
    date_to=None,
):
    """Filter CollectionRun records owned by the given user."""
    qs = CollectionRun.objects.filter(
        collection__workspace__owner=user
    ).select_related("collection", "environment", "triggered_by")

    if collection_id:
        qs = qs.filter(collection_id=collection_id)
    if status:
        qs = qs.filter(status=status)
    if environment_id:
        qs = qs.filter(environment_id=environment_id)
    if date_from:
        qs = qs.filter(created_at__date__gte=date_from)
    if date_to:
        qs = qs.filter(created_at__date__lte=date_to)
    return qs


def compute_analytics(user):
    """Compute pass rate, failure count, and response-time metrics for a user."""
    collection_runs = CollectionRun.objects.filter(collection__workspace__owner=user)
    agg = collection_runs.aggregate(
        total=Count("id"),
        completed=Count("id", filter=Q(status=CollectionRun.STATUS_COMPLETED)),
        failed=Count("id", filter=Q(status=CollectionRun.STATUS_FAILED)),
    )
    total = agg["total"] or 0
    completed = agg["completed"] or 0
    failed = agg["failed"] or 0
    pass_rate = round((completed / total) * 100, 2) if total > 0 else 0.0

    request_runs = Run.objects.filter(api_request__workspace__owner=user)
    if total == 0 and request_runs.exists():
        req_agg = request_runs.aggregate(
            total=Count("id"),
            completed=Count("id", filter=Q(status_code__gte=200, status_code__lt=400)),
            failed=Count("id", filter=Q(status_code__isnull=True) | Q(status_code__gte=400)),
        )
        total = req_agg["total"] or 0
        completed = req_agg["completed"] or 0
        failed = req_agg["failed"] or 0
        pass_rate = round((completed / total) * 100, 2) if total > 0 else 0.0

    avg_response_ms = request_runs.aggregate(avg=Avg("response_time_ms"))["avg"]
    avg_response_ms = round(avg_response_ms, 2) if avg_response_ms is not None else 0.0

    recent_trends = list(
        request_runs.order_by("-created_at")
        .values("id", "status_code", "response_time_ms", "created_at")[:10]
    )

    return {
        "total_runs": total,
        "completed_runs": completed,
        "failed_runs": failed,
        "pass_rate": pass_rate,
        "avg_response_ms": avg_response_ms,
        "recent_trends": recent_trends,
    }


def compare_collection_runs(current_run, previous_run):
    """Compare two CollectionRun records and highlight differences."""
    cur_summary = current_run.summary or {}
    prev_summary = previous_run.summary or {}

    cur_passed = cur_summary.get("passed_count", 0)
    prev_passed = prev_summary.get("passed_count", 0)
    cur_failed = cur_summary.get("failed_count", 0)
    prev_failed = prev_summary.get("failed_count", 0)

    cur_duration_ms = None
    if current_run.started_at and current_run.finished_at:
        cur_duration_ms = round(
            (current_run.finished_at - current_run.started_at).total_seconds() * 1000, 2
        )

    prev_duration_ms = None
    if previous_run.started_at and previous_run.finished_at:
        prev_duration_ms = round(
            (previous_run.finished_at - previous_run.started_at).total_seconds() * 1000, 2
        )

    duration_delta_ms = None
    if cur_duration_ms is not None and prev_duration_ms is not None:
        duration_delta_ms = round(cur_duration_ms - prev_duration_ms, 2)

    return {
        "current_run_id": current_run.pk,
        "previous_run_id": previous_run.pk,
        "status_changed": current_run.status != previous_run.status,
        "current_status": current_run.status,
        "previous_status": previous_run.status,
        "passed_delta": cur_passed - prev_passed,
        "failed_delta": cur_failed - prev_failed,
        "new_failures": max(0, cur_failed - prev_failed),
        "duration_delta_ms": duration_delta_ms,
    }
