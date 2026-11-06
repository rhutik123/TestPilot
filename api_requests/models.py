from django.db import models

# Create your models here.

class APIRequest(models.Model):

    class HttpMethod(models.TextChoices):
        GET = "GET", "GET"
        POST = "POST", "POST"
        PUT = "PUT", "PUT"
        PATCH = "PATCH", "PATCH"
        DELETE = "DELETE", "DELETE"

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

    body = models.JSONField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]

    def __str__(self):
        return f"{self.method} - {self.name}"