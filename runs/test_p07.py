import json
from unittest.mock import patch

import httpx
from django.contrib.auth import get_user_model
from django.test import TestCase

from api_requests.models import APIRequest
from request_collections.models import Collection, CollectionRequest
from runs.execution import execute_collection
from runs.variables import apply_extraction_rules, substitute_variables
from test_cases.models import Assertion, TestCase as APITestCase
from workspaces.models import Environment, Workspace


User = get_user_model()


class VariableSubstitutionTests(TestCase):
    def test_substitute_variables_replaces_known_keys(self):
        result = substitute_variables(
            "{{base_url}}/api/products/{{product_id}}/",
            {"base_url": "http://127.0.0.1:8000", "product_id": 42},
        )
        self.assertEqual(result, "http://127.0.0.1:8000/api/products/42/")

    def test_apply_extraction_rules_extracts_nested_json_paths(self):
        variables = {}
        body = json.dumps({"data": {"token": "abc-123"}, "items": [{"id": 99}]})
        apply_extraction_rules(
            body,
            {"auth_token": "data.token", "first_id": "items.0.id"},
            variables,
        )
        self.assertEqual(variables["auth_token"], "abc-123")
        self.assertEqual(variables["first_id"], 99)


class CollectionExecutionTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="p07user", password="password123")
        self.workspace = Workspace.objects.create(owner=self.user, name="P07 Workspace")
        self.env = Environment.objects.create(
            workspace=self.workspace,
            name="Local",
            variables={"base_url": "https://example.com"},
        )
        self.collection = Collection.objects.create(
            workspace=self.workspace,
            name="Chained Suite",
        )

    @patch("api_requests.services.socket.getaddrinfo")
    def test_chained_collection_execution_passes_extracted_variables(self, mock_dns):
        mock_dns.return_value = [(2, 1, 6, "", ("93.184.216.34", 0))]

        req_login = APIRequest.objects.create(
            workspace=self.workspace,
            name="Login",
            method="POST",
            url="{{base_url}}/login",
        )
        req_profile = APIRequest.objects.create(
            workspace=self.workspace,
            name="Profile",
            method="GET",
            url="{{base_url}}/profile",
            headers={"Authorization": "Bearer {{auth_token}}"},
        )

        CollectionRequest.objects.create(
            collection=self.collection,
            api_request=req_login,
            position=1,
            extraction_rules={"auth_token": "token"},
        )
        CollectionRequest.objects.create(
            collection=self.collection,
            api_request=req_profile,
            position=2,
        )

        captured_auth = []

        def mock_handler(request):
            if request.url.path == "/login":
                return httpx.Response(200, json={"token": "secret-jwt-999"})
            captured_auth.append(request.headers.get("Authorization"))
            return httpx.Response(200, json={"user": "p07user"})

        client = httpx.Client(transport=httpx.MockTransport(mock_handler))
        result = execute_collection(self.collection, environment=self.env, client=client)

        self.assertEqual(result["status"], "passed")
        self.assertEqual(result["total_steps"], 2)
        self.assertEqual(result["passed_steps"], 2)
        self.assertEqual(result["skipped_steps"], 0)
        self.assertEqual(captured_auth, ["Bearer secret-jwt-999"])

    @patch("api_requests.services.socket.getaddrinfo")
    def test_stop_on_failure_skips_remaining_steps(self, mock_dns):
        mock_dns.return_value = [(2, 1, 6, "", ("93.184.216.34", 0))]

        req1 = APIRequest.objects.create(
            workspace=self.workspace, name="Step 1", method="GET", url="{{base_url}}/s1"
        )
        tc1 = APITestCase.objects.create(api_request=req1, name="Expect 200")
        Assertion.objects.create(test_case=tc1, assertion_type="status_equals", expected_value="200")

        req2 = APIRequest.objects.create(
            workspace=self.workspace, name="Step 2", method="GET", url="{{base_url}}/s2"
        )

        CollectionRequest.objects.create(collection=self.collection, api_request=req1, position=1)
        CollectionRequest.objects.create(collection=self.collection, api_request=req2, position=2)

        def mock_handler(request):
            return httpx.Response(500, json={"error": "boom"})

        client = httpx.Client(transport=httpx.MockTransport(mock_handler))

        stopped = execute_collection(
            self.collection, environment=self.env, stop_on_failure=True, client=client
        )
        self.assertEqual(stopped["status"], "failed")
        self.assertEqual(stopped["failed_steps"], 1)
        self.assertEqual(stopped["skipped_steps"], 1)
        self.assertEqual(stopped["steps"][1]["status"], "skipped")

        continued = execute_collection(
            self.collection, environment=self.env, stop_on_failure=False, client=client
        )
        self.assertEqual(continued["status"], "failed")
        self.assertEqual(continued["executed_steps"], 2)
        self.assertEqual(continued["skipped_steps"], 0)
