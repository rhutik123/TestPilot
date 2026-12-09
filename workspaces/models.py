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


class WorkspaceMember(models.Model):
    ROLE_OWNER = "OWNER"
    ROLE_EDITOR = "EDITOR"
    ROLE_VIEWER = "VIEWER"
    ROLE_CHOICES = [
        (ROLE_OWNER, "Owner"),
        (ROLE_EDITOR, "Editor"),
        (ROLE_VIEWER, "Viewer"),
    ]

    workspace = models.ForeignKey(
        Workspace,
        on_delete=models.CASCADE,
        related_name="members",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="workspace_memberships",
    )
    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default=ROLE_VIEWER,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["workspace", "user"],
                name="unique_member_per_workspace",
            )
        ]

    def __str__(self):
        return f"{self.user} in {self.workspace} ({self.role})"


def user_has_workspace_role(user, workspace, allowed_roles):
    """Return True if user owns the workspace or holds one of allowed_roles."""
    if not user or not user.is_authenticated:
        return False
    if workspace.owner_id == user.id:
        return True
    return WorkspaceMember.objects.filter(
        workspace=workspace,
        user=user,
        role__in=allowed_roles,
    ).exists()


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


class WorkspaceMember(models.Model):
    ROLE_OWNER = "OWNER"
    ROLE_EDITOR = "EDITOR"
    ROLE_VIEWER = "VIEWER"
    ROLE_CHOICES = [
        (ROLE_OWNER, "Owner"),
        (ROLE_EDITOR, "Editor"),
        (ROLE_VIEWER, "Viewer"),
    ]

    workspace = models.ForeignKey(
        Workspace,
        on_delete=models.CASCADE,
        related_name="members",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="workspace_memberships",
    )
    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default=ROLE_VIEWER,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["workspace", "user"],
                name="unique_member_per_workspace",
            )
        ]

    def __str__(self):
        return f"{self.user} in {self.workspace} ({self.role})"


def user_has_workspace_role(user, workspace, allowed_roles):
    """Return True if user owns the workspace or holds one of allowed_roles."""
    if not user or not user.is_authenticated:
        return False
    if workspace.owner_id == user.id:
        return True
    return WorkspaceMember.objects.filter(
        workspace=workspace,
        user=user,
        role__in=allowed_roles,
    ).exists()
