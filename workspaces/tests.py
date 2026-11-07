from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Workspace


User = get_user_model()


class WorkspaceOwnershipTests(TestCase):

    def setUp(self):
        self.user_a = User.objects.create_user(
            username="user_a",
            password="testpassword123"
        )

        self.user_b = User.objects.create_user(
            username="user_b",
            password="testpassword123"
        )

        self.workspace_a = Workspace.objects.create(
            owner=self.user_a,
            name="User A Workspace"
        )

        self.workspace_b = Workspace.objects.create(
            owner=self.user_b,
            name="User B Workspace"
        )

    def test_user_sees_only_own_workspaces(self):
        self.client.login(
            username="user_a",
            password="testpassword123"
        )

        response = self.client.get(reverse("workspace-list"))

        self.assertEqual(response.status_code, 200)

        self.assertContains(response, "User A Workspace")

        self.assertNotContains(response, "User B Workspace")

    def test_user_b_sees_only_own_workspaces(self):
        self.client.login(
            username="user_b",
            password="testpassword123"
        )

        response = self.client.get(reverse("workspace-list"))

        self.assertEqual(response.status_code, 200)

        self.assertContains(response, "User B Workspace")

        self.assertNotContains(response, "User A Workspace")

    def test_user_can_access_own_workspace(self):
        self.client.login(
            username="user_a",
            password="testpassword123"
        )

        response = self.client.get(
            reverse("workspace-detail", args=[self.workspace_a.pk])
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "User A Workspace")

    def test_user_cannot_access_another_users_workspace(self):
        self.client.login(
            username="user_a",
            password="testpassword123"
        )

        response = self.client.get(
            reverse("workspace-detail", args=[self.workspace_b.pk])
        )

        self.assertEqual(response.status_code, 404)

    def test_anonymous_user_cannot_access_workspace_detail(self):
        response = self.client.get(
            reverse("workspace-detail", args=[self.workspace_a.pk])
        )

        self.assertEqual(response.status_code, 302)
        self.assertRedirects(
            response,
            f"/accounts/login/?next=/workspaces/{self.workspace_a.pk}/"
        )