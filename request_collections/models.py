
from django.db import models


class Collection(models.Model):
    workspace = models.ForeignKey(
        "workspaces.Workspace",
        on_delete=models.CASCADE,
        related_name="collections",
    )

    name = models.CharField(max_length=150)

    description = models.TextField(blank=True)

    requests = models.ManyToManyField(
        "api_requests.APIRequest",
        through="CollectionRequest",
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
                name="unique_collection_name_per_workspace",
            )
        ]

    def __str__(self):
        return self.name


class CollectionRequest(models.Model):
    collection = models.ForeignKey(
        Collection,
        on_delete=models.CASCADE,
        related_name="collection_items",
    )

    api_request = models.ForeignKey(
        "api_requests.APIRequest",
        on_delete=models.CASCADE,
        related_name="collection_items",
    )

    position = models.PositiveIntegerField(default=0)
    extraction_rules = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ["position", "id"]
        constraints = [
            models.UniqueConstraint(
                fields=["collection", "api_request"],
                name="unique_request_per_collection",
            )
        ]

    def __str__(self):
        return f"{self.collection.name} - {self.api_request.name}"
