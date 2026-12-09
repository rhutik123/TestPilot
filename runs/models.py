from django.conf import settings
from django.db import models


class Run(models.Model):

    api_request = models.ForeignKey(
        "api_requests.APIRequest",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="runs"
    )

    request_snapshot = models.JSONField(default=dict)

    status_code = models.PositiveIntegerField(
        null=True,
        blank=True
    )

    response_time_ms = models.FloatField(
        null=True,
        blank=True
    )

    response_headers = models.JSONField(
        default=dict,
        blank=True
    )

    response_body = models.TextField(blank=True)

    response_truncated = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Run {self.id}"

    @property
    def total_assertions(self):
        return self.assertion_results.count()

    @property
    def passed_assertions(self):
        return self.assertion_results.filter(passed=True).count()

    @property
    def failed_assertions(self):
        return self.assertion_results.filter(passed=False).count()

    @property
    def assertions_passed(self):
        return (
            self.total_assertions > 0
            and self.failed_assertions == 0
        )

class AssertionResult(models.Model):
    run = models.ForeignKey(
        Run,
        on_delete=models.CASCADE,
        related_name="assertion_results",
    )

    assertion = models.ForeignKey(
        "test_cases.Assertion",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="results",
    )

    assertion_snapshot = models.JSONField(default=dict)

    passed = models.BooleanField()

    expected_value = models.JSONField(null=True, blank=True)

    actual_value = models.JSONField(null=True, blank=True)

    message = models.TextField()

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        status = "PASS" if self.passed else "FAIL"
        return f"Assertion Result {self.pk} - {status}"


class CollectionRun(models.Model):
    STATUS_PENDING = "PENDING"
    STATUS_RUNNING = "RUNNING"
    STATUS_COMPLETED = "COMPLETED"
    STATUS_FAILED = "FAILED"
    STATUS_CHOICES = [
        (STATUS_PENDING, "Pending"),
        (STATUS_RUNNING, "Running"),
        (STATUS_COMPLETED, "Completed"),
        (STATUS_FAILED, "Failed"),
    ]

    collection = models.ForeignKey(
        "request_collections.Collection",
        on_delete=models.CASCADE,
        related_name="collection_runs",
    )
    environment = models.ForeignKey(
        "workspaces.Environment",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="collection_runs",
    )
    triggered_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="collection_runs",
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_PENDING,
    )
    stop_on_failure = models.BooleanField(default=True)
    celery_task_id = models.CharField(max_length=255, blank=True)
    summary = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    started_at = models.DateTimeField(null=True, blank=True)
    finished_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"CollectionRun {self.pk} ({self.status})"


class CollectionSchedule(models.Model):
    collection = models.ForeignKey(
        "request_collections.Collection",
        on_delete=models.CASCADE,
        related_name="schedules",
    )
    environment = models.ForeignKey(
        "workspaces.Environment",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="schedules",
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="collection_schedules",
    )
    interval_minutes = models.PositiveIntegerField(default=60)
    timezone_name = models.CharField(max_length=64, default="UTC")
    is_enabled = models.BooleanField(default=True)
    is_dispatching = models.BooleanField(default=False)
    last_run_at = models.DateTimeField(null=True, blank=True)
    next_run_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Schedule {self.pk} for {self.collection_id} (every {self.interval_minutes}m)"


class Notification(models.Model):
    LEVEL_INFO = "INFO"
    LEVEL_SUCCESS = "SUCCESS"
    LEVEL_ERROR = "ERROR"
    LEVEL_CHOICES = [
        (LEVEL_INFO, "Info"),
        (LEVEL_SUCCESS, "Success"),
        (LEVEL_ERROR, "Error"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notifications",
    )
    collection_run = models.ForeignKey(
        CollectionRun,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="notifications",
    )
    title = models.CharField(max_length=200)
    message = models.TextField()
    level = models.CharField(max_length=20, choices=LEVEL_CHOICES, default=LEVEL_INFO)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Notification {self.pk}: {self.title}"
