
from django.db import models
import json
from django.core.exceptions import ValidationError


class APIRequest(models.Model):

    class HttpMethod(models.TextChoices):
        GET = "GET", "GET"
        POST = "POST", "POST"
        PUT = "PUT", "PUT"
        PATCH = "PATCH", "PATCH"
        DELETE = "DELETE", "DELETE"

    class BodyType(models.TextChoices):
        NONE = "none", "None"
        JSON = "json", "JSON"
        TEXT = "text", "Text"

    workspace = models.ForeignKey(
        "workspaces.Workspace",
        on_delete=models.CASCADE,
        related_name="api_requests"
    )

    name = models.CharField(max_length=150)

    method = models.CharField(
        max_length=10,
        choices=HttpMethod.choices,
        default=HttpMethod.GET
    )

    url = models.URLField(max_length=2000)

    headers = models.JSONField(default=dict, blank=True)

    query_params = models.JSONField(default=dict, blank=True)

    body_type = models.CharField(
        max_length=10,
        choices=BodyType.choices,
        default=BodyType.NONE
    )

    body = models.TextField(blank=True, default="")

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]

    def __str__(self):
        return f"{self.method} - {self.name}"

    def clean(self):
        if self.body_type == self.BodyType.NONE and self.body.strip():
            raise ValidationError({
                "body": "body must be empty when body type is None."
            })

        if self.body_type == self.BodyType.JSON and self.body:
            try:
                json.loads(self.body)
            except json.JSONDecodeError:
                raise ValidationError({
                    "body": "Enter valid JSON."
                })