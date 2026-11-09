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