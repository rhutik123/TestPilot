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