
import httpx
from unittest.mock import patch
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from workspaces.models import Workspace
from api_requests.models import APIRequest
from .models import Run, AssertionResult
from .services import save_run
from .execution import execute_and_save
import socket
from api_requests.services import execute_request
from test_cases.models import Assertion, TestCase as APITestCase

class SaveRunTests(TestCase):

    def setUp(self):
        user = get_user_model().objects.create_user(
            username="testuser",
            password="testpassword123"
        )

        self.workspace = Workspace.objects.create(
            owner=user,
            name="Test Workspace"
        )

        self.api_request = APIRequest.objects.create(
            workspace=self.workspace,
            name="Test Request",
            method="POST",
            url="https://example.com/api/products/",
            headers={
                "Authorization": "Bearer secret-token",
                "Content-Type": "application/json",
            },
            query_params={"page": "1"},
            body_type="json",
            body='{"name": "Laptop"}',
        )

        self.response = httpx.Response(
            201,
            json={"message": "Product created"},
            headers={"Content-Type": "application/json"},
        )

    def test_response_details_are_saved(self):
        run = save_run(
            self.api_request,
            self.response,
            125.5
        )

        self.assertEqual(run.status_code, 201)
        self.assertEqual(run.response_time_ms, 125.5)
        self.assertEqual(
            run.response_body,
            '{"message":"Product created"}'
        )

        self.assertEqual(
            run.response_headers["content-type"],
            "application/json"
        )

        self.assertEqual(
            Run.objects.filter(pk=run.pk).count(),
            1
        )

    def test_sensitive_headers_are_redacted(self):
        run = save_run(
            self.api_request,
            self.response,
            100
        )

        self.assertEqual(
            run.request_snapshot["headers"]["Authorization"],
            "[REDACTED]"
        )

        self.assertEqual(
            run.request_snapshot["headers"]["Content-Type"],
            "application/json"
        )

    def test_non_json_response_is_saved(self):
        response = httpx.Response(
            200,
            text="<message>Hello World</message>",
            headers={"Content-Type": "application/xml"},
        )

        run = save_run(
            self.api_request,
            response,
            80
        )

        self.assertEqual(
            run.response_body,
            "<message>Hello World</message>"
        )


    def test_multiple_executions_create_separate_runs(self):
        first_run = save_run(
            self.api_request,
            self.response,
            100
        )

        second_run = save_run(
            self.api_request,
            self.response,
            150
        )

        self.assertNotEqual(first_run.pk, second_run.pk)

        self.assertEqual(
            Run.objects.filter(api_request=self.api_request).count(),
            2
        )

    def test_run_history_survives_api_request_deletion(self):
        run = save_run(
            self.api_request,
            self.response,
            100
        )

        self.api_request.delete()

        run.refresh_from_db()

        self.assertIsNone(run.api_request)
        self.assertEqual(run.status_code, 201)
        self.assertTrue(run.request_snapshot)



    def test_http_404_response_is_saved(self):
        response = httpx.Response(
            404,
            json={"error": "Product not found"}
        )

        run = save_run(
            self.api_request,
            response,
            95.5
        )

        self.assertEqual(run.status_code, 404)
        self.assertIn("Product not found", run.response_body)

    def test_http_500_response_is_saved(self):
        response = httpx.Response(
            500,
            text="Internal Server Error"
        )

        run = save_run(
            self.api_request,
            response,
            200
        )

        self.assertEqual(run.status_code, 500)
        self.assertEqual(
            run.response_body,
            "Internal Server Error"
        )

    def test_request_snapshot_contains_request_details(self):
        run = save_run(
            self.api_request,
            self.response,
            100
        )

        snapshot = run.request_snapshot

        self.assertEqual(snapshot["name"], "Test Request")
        self.assertEqual(snapshot["method"], "POST")
        self.assertEqual(
            snapshot["url"],
            "https://example.com/api/products/"
        )
        self.assertEqual(snapshot["body_type"], "json")
        self.assertEqual(snapshot["query_params"]["page"], "1")

    def test_sensitive_query_parameters_are_redacted(self):
        self.api_request.query_params = {
            "page": "1",
            "api_key": "secret-api-key",
            "access_token": "secret-access-token",
        }

        run = save_run(
            self.api_request,
            self.response,
            100
        )

        params = run.request_snapshot["query_params"]

        self.assertEqual(params["page"], "1")
        self.assertEqual(params["api_key"], "[REDACTED]")
        self.assertEqual(
            params["access_token"],
            "[REDACTED]"
        )

    def test_sensitive_response_headers_are_redacted(self):
        response = httpx.Response(
            200,
            text="Success",
            headers={
                "Content-Type": "text/plain",
                "Set-Cookie": "sessionid=secret-session",
                "X-API-Key": "secret-key",
            }
        )

        run = save_run(
            self.api_request,
            response,
            100
        )

        self.assertEqual(
            run.response_headers["set-cookie"],
            "[REDACTED]"
        )
        self.assertEqual(
            run.response_headers["x-api-key"],
            "[REDACTED]"
        )
        self.assertEqual(
            run.response_headers["content-type"],
            "text/plain"
        )

    def test_saved_run_can_be_retrieved_from_database(self):
        run = save_run(
            self.api_request,
            self.response,
            125
        )

        saved_run = Run.objects.get(pk=run.pk)

        self.assertEqual(saved_run.status_code, 201)
        self.assertEqual(saved_run.response_time_ms, 125)
        self.assertEqual(saved_run.api_request, self.api_request)
        self.assertEqual(
            saved_run.request_snapshot["name"],
            "Test Request"
        )


    def test_execute_and_save_creates_run(self):
        def mock_handler(request):
            return httpx.Response(
                200,
                json={"message": "Execution successful"}
            )

        transport = httpx.MockTransport(mock_handler)

        with httpx.Client(transport=transport) as client:
            run = execute_and_save(
                self.api_request,
                client=client
            )

        saved_run = Run.objects.get(pk=run.pk)

        self.assertEqual(saved_run.status_code, 200)
        self.assertGreaterEqual(saved_run.response_time_ms, 0)
        self.assertEqual(saved_run.api_request, self.api_request)
        self.assertIn(
            "Execution successful",
            saved_run.response_body
        )


    def test_execute_and_save_records_http_error(self):
        def mock_handler(request):
            return httpx.Response(
                404,
                json={"error": "Resource not found"}
            )

        transport = httpx.MockTransport(mock_handler)

        with httpx.Client(transport=transport) as client:
            run = execute_and_save(
                self.api_request,
                client=client
            )

        self.assertEqual(run.status_code, 404)
        self.assertIn(
            "Resource not found",
            run.response_body
        )

        self.assertEqual(
            Run.objects.filter(api_request=self.api_request).count(),
            1
        )


    def test_connection_failure_creates_run(self):
        def mock_handler(request):
            raise httpx.ConnectError(
                "Connection failed",
                request=request
            )

        transport = httpx.MockTransport(mock_handler)

        with httpx.Client(transport=transport) as client:
            run = execute_and_save(
                self.api_request,
                client=client
            )

        self.assertIsNone(run.status_code)
        self.assertIn("ConnectError", run.response_body)
        self.assertGreaterEqual(run.response_time_ms, 0)
        self.assertEqual(run.api_request, self.api_request)

        self.assertEqual(
            Run.objects.filter(api_request=self.api_request).count(),
            1
        )


    def test_timeout_failure_creates_run(self):
        def mock_handler(request):
            raise httpx.ReadTimeout(
                "Request timed out",
                request=request
            )

        transport = httpx.MockTransport(mock_handler)

        with httpx.Client(transport=transport) as client:
            run = execute_and_save(
                self.api_request,
                client=client
            )

        self.assertIsNone(run.status_code)
        self.assertIn("ReadTimeout", run.response_body)
        self.assertGreaterEqual(run.response_time_ms, 0)

        self.assertEqual(
            Run.objects.filter(api_request=self.api_request).count(),
            1
        )


    def test_user_can_access_run_history(self):
        self.client.force_login(self.workspace.owner)

        save_run(self.api_request, self.response, 100)

        response = self.client.get(
            reverse("run-history")
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "runs/run_history.html")
        self.assertEqual(len(response.context["runs"]), 1)

    def test_user_can_view_own_run_detail(self):
        self.client.force_login(self.workspace.owner)

        run = save_run(self.api_request, self.response, 100)

        response = self.client.get(
            reverse("run-detail", args=[run.id])
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "runs/run_detail.html")
        self.assertEqual(response.context["run"], run)

    def test_user_cannot_view_another_users_run(self):
        other_user = get_user_model().objects.create_user(
            username="otheruser",
            password="testpassword123"
        )

        other_workspace = Workspace.objects.create(
            owner=other_user,
            name="Other Workspace"
        )

        other_request = APIRequest.objects.create(
            workspace=other_workspace,
            name="Other Request",
            method="GET",
            url="https://example.com/api/"
        )

        other_run = save_run(
            other_request,
            self.response,
            100
        )

        self.client.force_login(self.workspace.owner)

        response = self.client.get(
            reverse("run-detail", args=[other_run.id])
        )

        self.assertEqual(response.status_code, 404)

    def test_anonymous_user_cannot_access_run_history(self):
        response = self.client.get(
            reverse("run-history")
        )

        self.assertEqual(response.status_code, 302)
        self.assertIn("/accounts/login/", response.url)

    def test_run_history_only_shows_own_runs(self):
        other_user = get_user_model().objects.create_user(
            username="anotheruser",
            password="testpassword123"
        )

        other_workspace = Workspace.objects.create(
            owner=other_user,
            name="Another Workspace"
        )

        other_request = APIRequest.objects.create(
            workspace=other_workspace,
            name="Another Request",
            method="GET",
            url="https://example.com/api/"
        )

        save_run(self.api_request, self.response, 100)
        save_run(other_request, self.response, 100)

        self.client.force_login(self.workspace.owner)

        response = self.client.get(
            reverse("run-history")
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["runs"]), 1)
        self.assertEqual(
            response.context["runs"][0].api_request,
            self.api_request
        )


    @patch("api_requests.services.socket.getaddrinfo")
    def test_hostname_with_mixed_public_and_private_ips_is_rejected(self, mock_dns):
        self.api_request.url = "https://example.com/api/"

        mock_dns.return_value = [
            (
                socket.AF_INET,
                socket.SOCK_STREAM,
                6,
                "",
                ("93.184.216.34", 443),
            ),
            (
                socket.AF_INET,
                socket.SOCK_STREAM,
                6,
                "",
                ("192.168.1.10", 443),
            ),
        ]

        with self.assertRaises(ValueError):
            execute_request(self.api_request)

    @patch("api_requests.services.socket.getaddrinfo")
    def test_hostname_with_no_dns_results_is_rejected(self, mock_dns):
        self.api_request.url = "https://example.com/api/"
        mock_dns.return_value = []

        with self.assertRaises(ValueError):
            execute_request(self.api_request)


    def test_nested_sensitive_values_are_redacted(self):
        self.api_request.headers = {
            "Content-Type": "application/json",
            "credentials": {
                "password": "secret123",
                "username": "testuser",
            },
        }
        self.api_request.save()

        run = save_run(self.api_request, self.response, 100)

        headers = run.request_snapshot["headers"]

        self.assertEqual(
            headers["credentials"]["password"],
            "[REDACTED]"
        )
        self.assertEqual(
            headers["credentials"]["username"],
            "testuser"
        )

    def test_sensitive_values_inside_lists_are_redacted(self):
        self.api_request.headers = {
            "credentials": [
                {"password": "secret123"},
                {"api_key": "secret-api-key"},
            ]
        }
        self.api_request.save()

        run = save_run(self.api_request, self.response, 100)

        credentials = run.request_snapshot["headers"]["credentials"]

        self.assertEqual(
            credentials[0]["password"],
            "[REDACTED]"
        )
        self.assertEqual(
            credentials[1]["api_key"],
            "[REDACTED]"
        )

    def test_sensitive_url_query_parameters_are_redacted(self):
        self.api_request.url = (
            "https://example.com/api/products/"
            "?page=2&access_token=secret-token&api_key=secret-key"
        )
        self.api_request.save()

        run = save_run(self.api_request, self.response, 100)

        saved_url = run.request_snapshot["url"]

        self.assertIn("page=2", saved_url)
        self.assertIn("access_token=%5BREDACTED%5D", saved_url)
        self.assertIn("api_key=%5BREDACTED%5D", saved_url)

        self.assertNotIn("secret-token", saved_url)
        self.assertNotIn("secret-key", saved_url)

    def test_non_sensitive_url_parameters_are_preserved(self):
        self.api_request.url = (
            "https://example.com/api/products/"
            "?page=3&category=laptops"
        )
        self.api_request.save()

        run = save_run(self.api_request, self.response, 100)

        saved_url = run.request_snapshot["url"]

        self.assertIn("page=3", saved_url)
        self.assertIn("category=laptops", saved_url)

    def test_redaction_does_not_modify_original_data(self):
        original_headers = {
            "Authorization": "Bearer secret-token",
            "credentials": {
                "password": "secret123",
                "username": "testuser",
            },
        }

        self.api_request.headers = original_headers
        self.api_request.save()

        run = save_run(self.api_request, self.response, 100)

        # Original data should remain unchanged.
        self.assertEqual(
            self.api_request.headers["Authorization"],
            "Bearer secret-token"
        )

        self.assertEqual(
            self.api_request.headers["credentials"]["password"],
            "secret123"
        )

        # Saved execution history should contain redacted values.
        saved_headers = run.request_snapshot["headers"]

        self.assertEqual(
            saved_headers["Authorization"],
            "[REDACTED]"
        )

        self.assertEqual(
            saved_headers["credentials"]["password"],
            "[REDACTED]"
        )


    @patch("api_requests.services.socket.getaddrinfo")
    @patch("api_requests.services.MAX_REQUEST_BODY_BYTES", 5)
    def test_oversized_request_body_is_rejected_and_saved(
        self, mock_dns
    ):
        mock_dns.return_value = [
            (
                socket.AF_INET,
                socket.SOCK_STREAM,
                6,
                "",
                ("93.184.216.34", 443),
            )
        ]

        self.api_request.body = "This body is too large."
        self.api_request.body_type = "text"
        self.api_request.save()

        run = execute_and_save(self.api_request)

        self.assertIsNone(run.status_code)
        self.assertIn("exceeds", run.response_body)
        self.assertFalse(run.response_truncated)

    @patch("api_requests.services.socket.getaddrinfo")
    @patch("api_requests.services.MAX_RESPONSE_BYTES", 10)
    def test_oversized_response_is_truncated(self, mock_dns):
        mock_dns.return_value = [
            (
                socket.AF_INET,
                socket.SOCK_STREAM,
                6,
                "",
                ("93.184.216.34", 443),
            )
        ]

        def mock_handler(request):
            return httpx.Response(
                200,
                content=b"0123456789ABCDEFGHIJ",
            )

        transport = httpx.MockTransport(mock_handler)

        with httpx.Client(transport=transport) as client:
            run = execute_and_save(
                self.api_request,
                client=client,
            )

        self.assertEqual(run.status_code, 200)
        self.assertEqual(run.response_body, "0123456789")
        self.assertTrue(run.response_truncated)

    @patch("api_requests.services.socket.getaddrinfo")
    @patch("api_requests.services.MAX_RESPONSE_BYTES", 100)
    def test_normal_response_is_not_truncated(self, mock_dns):
        mock_dns.return_value = [
            (
                socket.AF_INET,
                socket.SOCK_STREAM,
                6,
                "",
                ("93.184.216.34", 443),
            )
        ]

        def mock_handler(request):
            return httpx.Response(
                200,
                content=b"Normal response",
            )

        transport = httpx.MockTransport(mock_handler)

        with httpx.Client(transport=transport) as client:
            run = execute_and_save(
                self.api_request,
                client=client,
            )

        self.assertEqual(run.response_body, "Normal response")
        self.assertFalse(run.response_truncated)

    @patch("api_requests.services.socket.getaddrinfo")
    @patch("api_requests.services.MAX_RESPONSE_BYTES", 10)
    def test_response_at_exact_limit_is_not_truncated(
        self, mock_dns
    ):
        mock_dns.return_value = [
            (
                socket.AF_INET,
                socket.SOCK_STREAM,
                6,
                "",
                ("93.184.216.34", 443),
            )
        ]

        def mock_handler(request):
            return httpx.Response(
                200,
                content=b"0123456789",
            )

        transport = httpx.MockTransport(mock_handler)

        with httpx.Client(transport=transport) as client:
            run = execute_and_save(
                self.api_request,
                client=client,
            )

        self.assertEqual(run.response_body, "0123456789")
        self.assertFalse(run.response_truncated)



    def test_truncated_response_warning_is_displayed(self):
        run = Run.objects.create(
            api_request=self.api_request,
            request_snapshot={"name": "Test Request"},
            status_code=200,
            response_body="Partial response",
            response_truncated=True,
        )

        self.client.force_login(self.workspace.owner)

        response = self.client.get(
            reverse("run-detail", args=[run.id])
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Response truncated!")
        self.assertContains(response, "first 1 MB")

    def test_truncated_response_warning_is_not_displayed_for_normal_response(self):
        run = Run.objects.create(
            api_request=self.api_request,
            request_snapshot={"name": "Test Request"},
            status_code=200,
            response_body="Complete response",
            response_truncated=False,
        )

        self.client.force_login(self.workspace.owner)

        response = self.client.get(
            reverse("run-detail", args=[run.id])
        )

        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "Response truncated!")



class AssertionResultRelationshipTests(TestCase):

    def setUp(self):
        self.run = Run.objects.create(
            request_snapshot={"method": "GET"},
        )

        self.assertion = Assertion.objects.create(
            assertion_type="status_equals",
            expected_value=200,
        )

        self.result = AssertionResult.objects.create(
            run=self.run,
            assertion=self.assertion,
            assertion_snapshot={
                "assertion_type": "status_equals",
                "expected_value": 200,
            },
            passed=True,
            expected_value=200,
            actual_value=200,
            message="Expected status 200, received 200.",
        )

    def test_run_can_have_multiple_assertion_results(self):
        AssertionResult.objects.create(
            run=self.run,
            assertion=self.assertion,
            assertion_snapshot={
                "assertion_type": "status_equals",
            },
            passed=False,
            expected_value=200,
            actual_value=404,
            message="Expected status 200, received 404.",
        )

        self.assertEqual(
            self.run.assertion_results.count(),
            2,
        )

    def test_deleting_run_deletes_assertion_results(self):
        result_id = self.result.id

        self.run.delete()

        self.assertFalse(
            AssertionResult.objects.filter(id=result_id).exists()
        )

    def test_deleting_assertion_preserves_result(self):
        result_id = self.result.id

        self.assertion.delete()

        self.result.refresh_from_db()

        self.assertIsNone(self.result.assertion)
        self.assertTrue(
            AssertionResult.objects.filter(id=result_id).exists()
        )

        self.assertEqual(
            self.result.assertion_snapshot["assertion_type"],
            "status_equals",
        )



    def test_total_assertions_count(self):
        self.assertEqual(self.run.total_assertions, 1)

    def test_passed_assertions_count(self):
        self.assertEqual(self.run.passed_assertions, 1)

    def test_failed_assertions_count(self):
        AssertionResult.objects.create(
            run=self.run,
            assertion=self.assertion,
            assertion_snapshot={
                "assertion_type": "status_equals",
            },
            passed=False,
            expected_value=200,
            actual_value=404,
            message="Expected status 200, received 404.",
        )

        self.assertEqual(self.run.failed_assertions, 1)

    def test_assertions_passed_returns_false_when_one_fails(self):
        AssertionResult.objects.create(
            run=self.run,
            assertion=self.assertion,
            assertion_snapshot={
                "assertion_type": "status_equals",
            },
            passed=False,
            expected_value=200,
            actual_value=404,
            message="Expected status 200, received 404.",
        )

        self.assertFalse(self.run.assertions_passed)

    def test_assertions_passed_returns_false_when_no_results_exist(self):
        empty_run = Run.objects.create(
            request_snapshot={"method": "GET"},
        )

        self.assertFalse(empty_run.assertions_passed)



class AssertionExecutionIntegrationTests(TestCase):

    def setUp(self):
        user = get_user_model().objects.create_user(
            username="integrationuser",
            password="testpassword123",
        )

        self.workspace = Workspace.objects.create(
            owner=user,
            name="Integration Workspace",
        )

        self.api_request = APIRequest.objects.create(
            workspace=self.workspace,
            name="Get Product",
            method="GET",
            url="https://example.com/api/products/1/",
        )

    def create_test_case(self, name):
        return APITestCase.objects.create(
            api_request=self.api_request,
            name=name,
        )

    def execute_with_mock_response(self, response_data, status_code=200):
        def mock_handler(request):
            return httpx.Response(
                status_code,
                json=response_data,
            )

        transport = httpx.MockTransport(mock_handler)

        with httpx.Client(transport=transport) as client:
            return execute_and_save(
                self.api_request,
                client=client,
            )

    @patch("api_requests.services.socket.getaddrinfo")
    def test_execution_saves_passed_and_failed_assertion_results(
        self, mock_dns
    ):
        mock_dns.return_value = [
            (
                socket.AF_INET,
                socket.SOCK_STREAM,
                6,
                "",
                ("93.184.216.34", 443),
            )
        ]

        test_case = self.create_test_case(
            "Verify Product Response"
        )

        Assertion.objects.create(
            test_case=test_case,
            assertion_type="status_equals",
            expected_value=200,
        )

        Assertion.objects.create(
            test_case=test_case,
            assertion_type="contains_text",
            expected_value="Missing Product",
        )

        run = self.execute_with_mock_response(
            {"message": "Execution successful"}
        )

        self.assertEqual(run.total_assertions, 2)
        self.assertEqual(run.passed_assertions, 1)
        self.assertEqual(run.failed_assertions, 1)
        self.assertFalse(run.assertions_passed)

        results = run.assertion_results.order_by("created_at")

        self.assertTrue(results[0].passed)
        self.assertEqual(results[0].expected_value, 200)
        self.assertEqual(results[0].actual_value, 200)

        self.assertFalse(results[1].passed)
        self.assertEqual(
            results[1].expected_value,
            "Missing Product",
        )

    @patch("api_requests.services.socket.getaddrinfo")
    def test_multiple_test_cases_are_evaluated(
        self, mock_dns
    ):
        mock_dns.return_value = [
            (
                socket.AF_INET,
                socket.SOCK_STREAM,
                6,
                "",
                ("93.184.216.34", 443),
            )
        ]

        first_test_case = self.create_test_case(
            "Verify Status"
        )

        second_test_case = self.create_test_case(
            "Verify Response Content"
        )

        Assertion.objects.create(
            test_case=first_test_case,
            assertion_type="status_equals",
            expected_value=200,
        )

        Assertion.objects.create(
            test_case=second_test_case,
            assertion_type="contains_text",
            expected_value="Execution successful",
        )

        run = self.execute_with_mock_response(
            {"message": "Execution successful"}
        )

        self.assertEqual(run.total_assertions, 2)
        self.assertEqual(run.passed_assertions, 2)
        self.assertEqual(run.failed_assertions, 0)
        self.assertTrue(run.assertions_passed)

    @patch("api_requests.services.socket.getaddrinfo")
    def test_execution_without_test_cases_creates_run(
        self, mock_dns
    ):
        mock_dns.return_value = [
            (
                socket.AF_INET,
                socket.SOCK_STREAM,
                6,
                "",
                ("93.184.216.34", 443),
            )
        ]

        run = self.execute_with_mock_response(
            {"message": "Execution successful"}
        )

        self.assertIsNotNone(run.pk)
        self.assertEqual(run.status_code, 200)
        self.assertEqual(run.total_assertions, 0)
        self.assertEqual(run.passed_assertions, 0)
        self.assertEqual(run.failed_assertions, 0)
        self.assertFalse(run.assertions_passed)


    @patch("api_requests.services.socket.getaddrinfo")
    def test_sensitive_header_values_are_redacted_in_assertion_results(
        self, mock_dns
    ):
        mock_dns.return_value = [
            (
                socket.AF_INET,
                socket.SOCK_STREAM,
                6,
                "",
                ("93.184.216.34", 443),
            )
        ]

        test_case = self.create_test_case(
            "Verify Authorization Header"
        )

        Assertion.objects.create(
            test_case=test_case,
            assertion_type="header_equals",
            expected_value="secret-token",
            configuration={"header": "Authorization"},
        )

        def mock_handler(request):
            return httpx.Response(
                200,
                headers={"Authorization": "secret-token"},
            )

        transport = httpx.MockTransport(mock_handler)

        with httpx.Client(transport=transport) as client:
            run = execute_and_save(
                self.api_request,
                client=client,
            )

        result = run.assertion_results.get()

        self.assertTrue(result.passed)
        self.assertEqual(result.expected_value, "[REDACTED]")
        self.assertEqual(result.actual_value, "[REDACTED]")
        self.assertEqual(
            result.assertion_snapshot["expected_value"],
            "[REDACTED]",
        )
        self.assertNotIn("secret-token", result.message)

    @patch("api_requests.services.socket.getaddrinfo")
    def test_sensitive_json_values_are_redacted_in_assertion_results(
        self, mock_dns
    ):
        mock_dns.return_value = [
            (
                socket.AF_INET,
                socket.SOCK_STREAM,
                6,
                "",
                ("93.184.216.34", 443),
            )
        ]

        test_case = self.create_test_case(
            "Verify Password Field"
        )

        Assertion.objects.create(
            test_case=test_case,
            assertion_type="json_path_equals",
            expected_value="secret123",
            configuration={"json_path": "password"},
        )

        run = self.execute_with_mock_response(
            {"password": "secret123"}
        )

        result = run.assertion_results.get()

        self.assertTrue(result.passed)
        self.assertEqual(result.expected_value, "[REDACTED]")
        self.assertEqual(result.actual_value, "[REDACTED]")
        self.assertEqual(
            result.assertion_snapshot["expected_value"],
            "[REDACTED]",
        )
        self.assertNotIn("secret123", result.message)
