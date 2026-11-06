from django.db import models

# Create your models here.

class Collection(models.Model):

    workspace = models.ForeignKey(
        "workspaces.Workspace",
        on_delete=models.CASCADE,
        related_name="collections"
    )

    name = models.CharField(max_length=150)

    description = models.TextField(blank=True)

    requests = models.ManyToManyField(
        "api_requests.APIRequest",
        related_name="collections",
        blank=True,
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]

        constraints = [
            models.UniqueConstraint(
                fields=["workspace", "name"],
                name="unique_collection_name_per_workspace"
            )
        ]

    def __str__(self):
        return self.name