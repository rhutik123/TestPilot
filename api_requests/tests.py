
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse
from workspaces.models import Workspace
from django.contrib.auth import get_user_model
from .models import APIRequest


class APIRequestValidationTests(TestCase):

    def setUp(self):
        User = get_user_model()

        self.user = User.objects.create_user(
            username="request_test_user",
            password="testpassword123"
        )

        self.workspace = Workspace.objects.create(
            owner=self.user,
            name="Request Test Workspace"
        )

    def test_json_body_accepts_valid_json(self):
        request = APIRequest(
            workspace=self.workspace,
            name="Valid JSON",
            method="POST",
            url="https://example.com/api/",
            body_type=APIRequest.BodyType.JSON,
            body='{"name": "Laptop"}'
        )

        request.full_clean()

    def test_json_body_rejects_invalid_json(self):
        request = APIRequest(
            workspace=self.workspace,
            name="Invalid JSON",
            method="POST",
            url="https://example.com/api/",
            body_type=APIRequest.BodyType.JSON,
            body="{name: Laptop}"
        )

        with self.assertRaises(ValidationError):
            request.full_clean()

    def test_none_body_rejects_nonempty_body(self):
        request = APIRequest(
            workspace=self.workspace,
            name="No Body",
            method="GET",
            url="https://example.com/api/",
            body_type=APIRequest.BodyType.NONE,
            body="Hello World"
        )

        with self.assertRaises(ValidationError):
            request.full_clean()

    def test_text_body_accepts_plain_text(self):
        request = APIRequest(
            workspace=self.workspace,
            name="Text Body",
            method="POST",
            url="https://example.com/api/",
            body_type=APIRequest.BodyType.TEXT,
            body="Hello World"
        )

        request.full_clean()

    def test_invalid_body_type_is_rejected(self):
        request = APIRequest(
            workspace=self.workspace,
            name="Invalid Body Type",
            method="POST",
            url="https://example.com/api/",
            body_type="xml",
            body="Hello"
        )

        with self.assertRaises(ValidationError):
            request.full_clean()

    def test_request_configuration_is_saved_and_retrieved(self):
        request = APIRequest.objects.create(
            workspace=self.workspace,
            name="Complete Request",
            method="POST",
            url="https://example.com/api/products/",
            headers={"Authorization": "Bearer test-token"},
            query_params={"page": 1, "limit": 10},
            body_type=APIRequest.BodyType.JSON,
            body='{"name": "Laptop", "price": 50000}'
        )

        saved_request = APIRequest.objects.get(pk=request.pk)

        self.assertEqual(saved_request.method, "POST")
        self.assertEqual(saved_request.url, "https://example.com/api/products/")
        self.assertEqual(
            saved_request.headers,
            {"Authorization": "Bearer test-token"}
        )
        self.assertEqual(
            saved_request.query_params,
            {"page": 1, "limit": 10}
        )
        self.assertEqual(saved_request.body_type, "json")
        self.assertEqual(
            saved_request.body,
            '{"name": "Laptop", "price": 50000}'
        )

    def test_user_cannot_edit_another_users_request(self):
        other_user = get_user_model().objects.create_user(
            username="otheruser",
            password="testpassword123"
        )

        other_workspace = Workspace.objects.create(
            owner=other_user,
            name="Other Workspace"
        )

        api_request = APIRequest.objects.create(
            workspace=other_workspace,
            name="Other User Request",
            method="GET",
            url="https://example.com/api/"
        )

        self.client.force_login(self.user)

        response = self.client.get(
            reverse(
                "api-request-edit",
                args=[other_workspace.id, api_request.id]
            )
        )

        self.assertEqual(response.status_code, 404)

    def test_user_cannot_edit_another_users_request(self):
        other_user = get_user_model().objects.create_user(
            username="otheruser",
            password="testpassword123"
        )

        other_workspace = Workspace.objects.create(
            owner=other_user,
            name="Other Workspace"
        )

        api_request = APIRequest.objects.create(
            workspace=other_workspace,
            name="Other User Request",
            method="GET",
            url="https://example.com/api/"
        )

        self.client.force_login(self.user)

        response = self.client.get(
            reverse(
                "api-request-edit",
                args=[other_workspace.id, api_request.id]
            )
        )

        self.assertEqual(response.status_code, 404)