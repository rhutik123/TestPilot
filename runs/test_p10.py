from unittest.mock import MagicMock, patch

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase

from api_requests.models import APIRequest
from api_requests.openapi_import import import_openapi_spec
from request_collections.models import Collection
from runs.smoke import run_performance_smoke_test
from workspaces.models import Workspace, WorkspaceMember, user_has_workspace_role

User = get_user_model()


class Phase10Tests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user(username="p10owner", password="password123")
        self.editor = User.objects.create_user(username="p10editor", password="password123")
        self.viewer = User.objects.create_user(username="p10viewer", password="password123")
        self.workspace = Workspace.objects.create(name="P10 WS", owner=self.owner)
        self.collection = Collection.objects.create(name="P10 Col", workspace=self.workspace)

    @patch("runs.management.commands.run_collection.execute_collection")
    def test_run_collection_management_command(self, mock_execute):
        mock_execute.return_value = {"steps": [{"status": "passed"}]}
        call_command("run_collection", self.collection.pk)
        mock_execute.assert_called_once()

    def test_import_openapi_spec_creates_draft_requests(self):
        spec = {
            "openapi": "3.0.0",
            "servers": [{"url": "https://api.example.com"}],
            "paths": {
                "/items": {
                    "get": {"summary": "List items"},
                    "post": {"summary": "Create item"},
                }
            },
        }
        created = import_openapi_spec(self.workspace, spec)
        self.assertEqual(len(created), 2)
        self.assertEqual(APIRequest.objects.filter(workspace=self.workspace).count(), 2)

    @patch("runs.smoke.execute_request")
    def test_performance_smoke_test_bounded_iterations(self, mock_exec):
        mock_exec.return_value = MagicMock(status_code=200)
        req = APIRequest.objects.create(
            workspace=self.workspace,
            name="Smoke Req",
            method="GET",
            url="https://api.example.com/health",
        )
        result = run_performance_smoke_test(req, iterations=3)
        self.assertEqual(result["iterations"], 3)
        self.assertEqual(result["status_codes"], [200, 200, 200])
        self.assertIn("p95_ms", result)

        with self.assertRaises(ValueError):
            run_performance_smoke_test(req, iterations=11)

    def test_workspace_member_rbac(self):
        WorkspaceMember.objects.create(
            workspace=self.workspace, user=self.editor, role=WorkspaceMember.ROLE_EDITOR
        )
        WorkspaceMember.objects.create(
            workspace=self.workspace, user=self.viewer, role=WorkspaceMember.ROLE_VIEWER
        )
        self.assertTrue(
            user_has_workspace_role(self.owner, self.workspace, [WorkspaceMember.ROLE_OWNER])
        )
        self.assertTrue(
            user_has_workspace_role(
                self.editor,
                self.workspace,
                [WorkspaceMember.ROLE_OWNER, WorkspaceMember.ROLE_EDITOR],
            )
        )
        self.assertFalse(
            user_has_workspace_role(
                self.viewer,
                self.workspace,
                [WorkspaceMember.ROLE_OWNER, WorkspaceMember.ROLE_EDITOR],
            )
        )
