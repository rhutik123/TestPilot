
from types import SimpleNamespace
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse

from workspaces.models import Workspace
from .models import APIRequest


ALLOWED_HOST = (
    "humble-space-guacamole-q6vvv96jqg624x7w-8000.app.github.dev"
)

TEST_URL = (
    f"https://{ALLOWED_HOST}/api/products/"
)


@override_settings(
    TESTPILOT_ALLOWED_API_HOSTS={ALLOWED_HOST}
)
class APIRequestExecutionViewTests(TestCase):

    def setUp(self):
        User = get_user_model()

        self.user = User.objects.create_user(
            username="testuser",
            password="testpassword123"
        )

        self.other_user = User.objects.create_user(
            username="otheruser",
            password="testpassword123"
        )

        self.workspace = Workspace.objects.create(
            owner=self.user,
            name="Test Workspace"
        )

        self.api_request = APIRequest.objects.create(
            workspace=self.workspace,
            name="Get Products",
            method="GET",
            url=TEST_URL,
            headers={},
            query_params={},
            body_type="none",
            body=""
        )

        self.execute_url = reverse(
            "api-request-execute",
            kwargs={
                "workspace_id": self.workspace.id,
                "request_id": self.api_request.id,
            }
        )

    @patch("api_requests.views.execute_and_save")
    def test_user_can_execute_own_request(self, mock_execute):
        mock_execute.return_value = SimpleNamespace(id=123)

        self.client.force_login(self.user)

        response = self.client.post(self.execute_url)

        self.assertEqual(response.status_code, 302)

        self.assertRedirects(
            response,
            reverse("run-detail", kwargs={"run_id": 123}),
            fetch_redirect_response=False
        )

        mock_execute.assert_called_once_with(self.api_request)

    @patch("api_requests.views.execute_and_save")
    def test_user_cannot_execute_another_users_request(
        self,
        mock_execute
    ):
        self.client.force_login(self.other_user)

        response = self.client.post(self.execute_url)

        self.assertEqual(response.status_code, 404)

        mock_execute.assert_not_called()

    @patch("api_requests.views.execute_and_save")
    def test_anonymous_user_cannot_execute_request(
        self,
        mock_execute
    ):
        response = self.client.post(self.execute_url)

        self.assertEqual(response.status_code, 302)

        self.assertIn(
            "/accounts/login/",
            response.url
        )

        mock_execute.assert_not_called()

    @patch("api_requests.views.execute_and_save")
    def test_disallowed_hostname_is_rejected(
        self,
        mock_execute
    ):
        self.client.force_login(self.user)

        self.api_request.url = "https://example.com/api/products/"
        self.api_request.save()

        response = self.client.post(self.execute_url)

        self.assertEqual(response.status_code, 403)

        mock_execute.assert_not_called()

    @patch("api_requests.views.execute_and_save")
    def test_get_method_is_not_allowed(
        self,
        mock_execute
    ):
        self.client.force_login(self.user)

        response = self.client.get(self.execute_url)

        self.assertEqual(response.status_code, 405)

        mock_execute.assert_not_called()


    @patch("api_requests.views.execute_and_save")
    def test_http_destination_is_rejected(self, mock_execute):
        self.client.force_login(self.user)

        self.api_request.url = (
            f"http://{ALLOWED_HOST}/api/products/"
        )
        self.api_request.save()

        response = self.client.post(self.execute_url)

        self.assertEqual(response.status_code, 403)
        mock_execute.assert_not_called()

    @patch("api_requests.views.execute_and_save")
    def test_non_standard_port_is_rejected(self, mock_execute):
        self.client.force_login(self.user)

        self.api_request.url = (
            f"https://{ALLOWED_HOST}:8443/api/products/"
        )
        self.api_request.save()

        response = self.client.post(self.execute_url)

        self.assertEqual(response.status_code, 403)
        mock_execute.assert_not_called()
