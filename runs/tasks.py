import logging
from datetime import timedelta

import httpx
from celery import shared_task
from django.db import transaction
from django.utils import timezone

from runs.execution import execute_collection
from runs.models import CollectionRun, CollectionSchedule, Notification

logger = logging.getLogger(__name__)


def _create_run_notification(collection_run, level, title, message):
    """Create an in-app notification for the user who triggered or owns the run."""
    recipient = collection_run.triggered_by or collection_run.collection.workspace.owner
    if recipient is None:
        return None
    return Notification.objects.create(
        user=recipient,
        collection_run=collection_run,
        level=level,
        title=title,
        message=message,
    )


@shared_task(
    bind=True,
    autoretry_for=(httpx.RequestError, ConnectionError, TimeoutError),
    retry_backoff=True,
    retry_backoff_max=60,
    max_retries=3,
)
def execute_collection_task(self, collection_run_id):
    """Execute a CollectionRun asynchronously in a Celery worker."""
    collection_run = CollectionRun.objects.select_related(
        "collection", "collection__workspace", "environment", "triggered_by"
    ).get(pk=collection_run_id)

    collection_run.status = CollectionRun.STATUS_RUNNING
    collection_run.started_at = timezone.now()
    if self.request.id and not collection_run.celery_task_id:
        collection_run.celery_task_id = str(self.request.id)
    collection_run.save(update_fields=["status", "started_at", "celery_task_id"])

    try:
        result = execute_collection(
            collection_run.collection,
            environment=collection_run.environment,
            stop_on_failure=collection_run.stop_on_failure,
        )
    except (httpx.RequestError, ConnectionError, TimeoutError) as exc:
        logger.warning(
            "Transient error in CollectionRun %s (attempt %s/%s): %s",
            collection_run_id,
            self.request.retries + 1,
            self.max_retries + 1,
            exc,
        )
        if self.request.retries >= self.max_retries:
            collection_run.status = CollectionRun.STATUS_FAILED
            collection_run.finished_at = timezone.now()
            collection_run.summary = {"error": "Transient network failure after retries."}
            collection_run.save(update_fields=["status", "finished_at", "summary"])
            _create_run_notification(
                collection_run,
                Notification.LEVEL_ERROR,
                f"Collection '{collection_run.collection.name}' failed",
                "Execution failed after maximum network retries.",
            )
        raise
    except Exception as exc:
        logger.exception("Non-retryable error in CollectionRun %s", collection_run_id)
        collection_run.status = CollectionRun.STATUS_FAILED
        collection_run.finished_at = timezone.now()
        collection_run.summary = {"error": str(exc)}
        collection_run.save(update_fields=["status", "finished_at", "summary"])
        _create_run_notification(
            collection_run,
            Notification.LEVEL_ERROR,
            f"Collection '{collection_run.collection.name}' failed",
            "Execution failed due to a configuration or runtime error.",
        )
        return {"status": collection_run.status, "error": str(exc)}

    steps = result.get("steps", [])
    passed_count = sum(1 for s in steps if s.get("status") == "passed")
    failed_count = sum(1 for s in steps if s.get("status") == "failed")
    skipped_count = sum(1 for s in steps if s.get("status") == "skipped")

    collection_run.status = (
        CollectionRun.STATUS_COMPLETED if failed_count == 0 else CollectionRun.STATUS_FAILED
    )
    collection_run.finished_at = timezone.now()
    collection_run.summary = {
        "passed_count": passed_count,
        "failed_count": failed_count,
        "skipped_count": skipped_count,
        "total_steps": len(steps),
    }
    collection_run.save(update_fields=["status", "finished_at", "summary"])

    level = (
        Notification.LEVEL_SUCCESS
        if collection_run.status == CollectionRun.STATUS_COMPLETED
        else Notification.LEVEL_ERROR
    )
    _create_run_notification(
        collection_run,
        level,
        f"Collection '{collection_run.collection.name}' {collection_run.status.lower()}",
        f"Passed: {passed_count}, Failed: {failed_count}, Skipped: {skipped_count}",
    )
    return collection_run.summary


@shared_task
def dispatch_due_schedules():
    """Find due CollectionSchedules and enqueue them without duplicate dispatch."""
    now = timezone.now()
    dispatched_ids = []

    due_schedules = CollectionSchedule.objects.filter(
        is_enabled=True,
        is_dispatching=False,
    ).select_related("collection", "environment", "created_by")

    for schedule in due_schedules:
        if schedule.next_run_at and schedule.next_run_at > now:
            continue

        with transaction.atomic():
            locked = CollectionSchedule.objects.select_for_update().get(pk=schedule.pk)
            if not locked.is_enabled or locked.is_dispatching:
                continue
            if locked.next_run_at and locked.next_run_at > now:
                continue
            locked.is_dispatching = True
            locked.save(update_fields=["is_dispatching"])

        try:
            collection_run = CollectionRun.objects.create(
                collection=schedule.collection,
                environment=schedule.environment,
                triggered_by=schedule.created_by,
                status=CollectionRun.STATUS_PENDING,
            )
            async_result = execute_collection_task.delay(collection_run.pk)
            collection_run.celery_task_id = str(async_result.id or "")
            collection_run.save(update_fields=["celery_task_id"])

            schedule.last_run_at = now
            schedule.next_run_at = now + timedelta(minutes=schedule.interval_minutes)
            dispatched_ids.append(collection_run.pk)
        finally:
            schedule.is_dispatching = False
            schedule.save(update_fields=["is_dispatching", "last_run_at", "next_run_at"])

    return dispatched_ids
