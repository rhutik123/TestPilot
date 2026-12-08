from django.conf import settings
from django.db import models

# Create your models here.

class Workspace(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="workspaces"
    )

    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]

        constraints = [
            models.UniqueConstraint(
            fields = ["owner", "name"],
            name = "unique_workspace_name_per_owner"
            )
        ]

    def __str__(self):
        return self.name

class Environment(models.Model):

    workspace = models.ForeignKey(
        Workspace,
        on_delete=models.CASCADE,
        related_name="environments"
    )

    name = models.CharField(max_length=150)

    variables = models.JSONField(default=dict, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]

        constraints = [
            models.UniqueConstraint(
                fields=["workspace", "name"],
                name="unique_environment_name_per_workspace"
            )
        ]

    def __str__(self):
        return self.name