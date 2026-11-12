from django.core.exceptions import ValidationError
from django.test import TestCase
from django.contrib.auth import get_user_model
from .models import Assertion
from workspaces.models import Workspace
from api_requests.models import APIRequest
from .models import Assertion, TestCase as APITestCase
from django.core.exceptions import ValidationError
from django.urls import reverse
from runs.models import Run, AssertionResult

from .models import TestCase as APITestCase, Assertion

class AssertionModelTests(TestCase):

    def test_create_valid_status_assertion(self):
        assertion = Assertion.objects.create(
            assertion_type="status_equals",
            expected_value=200,
        )

        self.assertEqual(assertion.assertion_type, "status_equals")
        self.assertEqual(assertion.expected_value, 200)
        self.assertEqual(assertion.configuration, {})

    def test_invalid_assertion_type_is_rejected(self):
        assertion = Assertion(
            assertion_type="invalid_type",
            expected_value=200,
        )

        with self.assertRaises(ValidationError):
            assertion.full_clean()

    def test_configuration_must_be_a_dictionary(self):
        assertion = Assertion(
            assertion_type="status_equals",
            expected_value=200,
            configuration=["invalid"],
        )

        with self.assertRaises(ValidationError):
            assertion.full_clean()

    def test_assertion_string_representation(self):
        assertion = Assertion(
            assertion_type="status_equals",
            expected_value=200,
        )

        self.assertEqual(str(assertion), "Status equals")

    def test_multiple_assertions_can_be_created(self):
        Assertion.objects.create(
            assertion_type="status_equals",
            expected_value=200,
        )

        Assertion.objects.create(
            assertion_type="contains_text",
            expected_value="success",
        )

        self.assertEqual(Assertion.objects.count(), 2)

import httpx

from .services import evaluate_assertion


class AssertionEvaluatorTests(TestCase):

    def test_status_assertion_passes(self):
        assertion = Assertion(
            assertion_type="status_equals",
            expected_value=200,
        )

        response = httpx.Response(200)

        result = evaluate_assertion(assertion, response, 150)

        self.assertTrue(result["passed"])
        self.assertEqual(
            result["message"],
            "Expected status 200, received 200."
        )

    def test_status_assertion_fails(self):
        assertion = Assertion(
            assertion_type="status_equals",
            expected_value=200,
        )

        response = httpx.Response(404)

        result = evaluate_assertion(assertion, response, 150)

        self.assertFalse(result["passed"])
        self.assertEqual(
            result["message"],
            "Expected status 200, received 404."
        )

    def test_unsupported_assertion_type_raises_error(self):
        assertion = Assertion(
            assertion_type="invalid_type",
            expected_value=200,
        )

        response = httpx.Response(200)

        with self.assertRaises(ValueError):
            evaluate_assertion(assertion, response, 150)



    def test_header_exists_passes(self):
        assertion = Assertion(
            assertion_type="header_exists",
            expected_value=None,
            configuration={"header": "Content-Type"},
        )
        response = httpx.Response(
            200,
            headers={"Content-Type": "application/json"},
        )

        result = evaluate_assertion(assertion, response, 150)

        self.assertTrue(result["passed"])

    def test_header_exists_fails(self):
        assertion = Assertion(
            assertion_type="header_exists",
            expected_value=None,
            configuration={"header": "X-API-Key"},
        )
        response = httpx.Response(200)

        result = evaluate_assertion(assertion, response, 150)

        self.assertFalse(result["passed"])

    def test_header_equals_passes(self):
        assertion = Assertion(
            assertion_type="header_equals",
            expected_value="application/json",
            configuration={"header": "Content-Type"},
        )
        response = httpx.Response(
            200,
            headers={"Content-Type": "application/json"},
        )

        result = evaluate_assertion(assertion, response, 150)

        self.assertTrue(result["passed"])

    def test_contains_text_passes(self):
        assertion = Assertion(
            assertion_type="contains_text",
            expected_value="success",
        )
        response = httpx.Response(
            200,
            text="Operation completed successfully.",
        )

        result = evaluate_assertion(assertion, response, 150)

        self.assertTrue(result["passed"])

    def test_response_time_threshold_passes(self):
        assertion = Assertion(
            assertion_type="response_time_less_than",
            expected_value=1000,
        )
        response = httpx.Response(200)

        result = evaluate_assertion(assertion, response, 500)

        self.assertTrue(result["passed"])

    def test_response_time_threshold_fails(self):
        assertion = Assertion(
            assertion_type="response_time_less_than",
            expected_value=1000,
        )
        response = httpx.Response(200)

        result = evaluate_assertion(assertion, response, 1200)

        self.assertFalse(result["passed"])

    def test_json_path_exists_passes(self):
        assertion = Assertion(
            assertion_type="json_path_exists",
            expected_value=None,
            configuration={"json_path": "product.name"},
        )
        response = httpx.Response(
            200,
            json={"product": {"name": "Laptop"}},
        )

        result = evaluate_assertion(assertion, response, 100)

        self.assertTrue(result["passed"])

    def test_json_path_exists_fails(self):
        assertion = Assertion(
            assertion_type="json_path_exists",
            expected_value=None,
            configuration={"json_path": "product.price"},
        )
        response = httpx.Response(
            200,
            json={"product": {"name": "Laptop"}},
        )

        result = evaluate_assertion(assertion, response, 100)

        self.assertFalse(result["passed"])

    def test_json_path_equals_passes(self):
        assertion = Assertion(
            assertion_type="json_path_equals",
            expected_value="Laptop",
            configuration={"json_path": "product.name"},
        )
        response = httpx.Response(
            200,
            json={"product": {"name": "Laptop"}},
        )

        result = evaluate_assertion(assertion, response, 100)

        self.assertTrue(result["passed"])

    def test_json_path_equals_fails(self):
        assertion = Assertion(
            assertion_type="json_path_equals",
            expected_value="Phone",
            configuration={"json_path": "product.name"},
        )
        response = httpx.Response(
            200,
            json={"product": {"name": "Laptop"}},
        )

        result = evaluate_assertion(assertion, response, 100)

        self.assertFalse(result["passed"])

    def test_json_path_exists_fails_with_empty_response(self):
        assertion = Assertion(
            assertion_type="json_path_exists",
            expected_value=None,
            configuration={"json_path": "product.name"},
        )

        response = httpx.Response(204)

        result = evaluate_assertion(assertion, response, 100)

        self.assertFalse(result["passed"])
        self.assertIn("invalid JSON", result["message"])

    def test_header_exists_fails_with_missing_configuration(self):
        assertion = Assertion(
            assertion_type="header_exists",
            expected_value=None,
            configuration={},
        )

        response = httpx.Response(200)

        with self.assertRaises(ValueError):
            evaluate_assertion(assertion, response, 100)

    def test_header_exists_fails_with_empty_header_name(self):
        assertion = Assertion(
            assertion_type="header_exists",
            expected_value=None,
            configuration={"header": ""},
        )

        response = httpx.Response(200)

        with self.assertRaises(ValueError):
            evaluate_assertion(assertion, response, 100)

    def test_json_path_exists_fails_with_empty_json_path(self):
        assertion = Assertion(
            assertion_type="json_path_exists",
            expected_value=None,
            configuration={"json_path": ""},
        )

        response = httpx.Response(
            200,
            json={"product": {"name": "Laptop"}},
        )

        with self.assertRaises(ValueError):
            evaluate_assertion(assertion, response, 100)


    def test_invalid_string_configuration_raises_error(self):
        assertion = Assertion(
            assertion_type="header_exists",
            expected_value=None,
            configuration="invalid",
        )

        response = httpx.Response(200)

        with self.assertRaises(ValueError):
            evaluate_assertion(assertion, response, 100)

    def test_none_configuration_raises_error(self):
        assertion = Assertion(
            assertion_type="header_exists",
            expected_value=None,
            configuration=None,
        )

        response = httpx.Response(200)

        with self.assertRaises(ValueError):
            evaluate_assertion(assertion, response, 100)

    def test_list_configuration_raises_error(self):
        assertion = Assertion(
            assertion_type="json_path_exists",
            expected_value=None,
            configuration=["product", "name"],
        )

        response = httpx.Response(
            200,
            json={"product": {"name": "Laptop"}},
        )

        with self.assertRaises(ValueError):
            evaluate_assertion(assertion, response, 100)


    def test_status_equals_rejects_string_expected_value(self):
        assertion = Assertion(
            assertion_type="status_equals",
            expected_value="200",
        )

        with self.assertRaises(ValidationError):
            assertion.full_clean()

    def test_header_equals_rejects_non_string_expected_value(self):
        assertion = Assertion(
            assertion_type="header_equals",
            expected_value=200,
            configuration={"header": "Content-Type"},
        )

        with self.assertRaises(ValidationError):
            assertion.full_clean()

    def test_contains_text_rejects_non_string_expected_value(self):
        assertion = Assertion(
            assertion_type="contains_text",
            expected_value=123,
        )

        with self.assertRaises(ValidationError):
            assertion.full_clean()

    def test_response_time_rejects_non_numeric_expected_value(self):
        assertion = Assertion(
            assertion_type="response_time_less_than",
            expected_value="500",
        )

        with self.assertRaises(ValidationError):
            assertion.full_clean()

    def test_response_time_rejects_negative_expected_value(self):
        assertion = Assertion(
            assertion_type="response_time_less_than",
            expected_value=-100,
        )

        with self.assertRaises(ValidationError):
            assertion.full_clean()

    def test_status_equals_rejects_boolean_expected_value(self):
        assertion = Assertion(
            assertion_type="status_equals",
            expected_value=True,
        )

        with self.assertRaises(ValidationError):
            assertion.full_clean()


class TestCaseRelationshipTests(TestCase):

    def setUp(self):
        User = get_user_model()

        self.user = User.objects.create_user(
            username="testuser",
            password="testpassword123",
        )

        self.workspace = Workspace.objects.create(
            owner=self.user,
            name="Test Workspace",
        )

        self.api_request = APIRequest.objects.create(
            workspace=self.workspace,
            name="Get Product",
            method="GET",
            url="https://example.com/api/products/1/",
        )

        self.test_case = APITestCase.objects.create(
            api_request=self.api_request,
            name="Verify Product Response",
        )

    def test_api_request_can_have_multiple_test_cases(self):
        APITestCase.objects.create(
            api_request=self.api_request,
            name="Verify Product Error",
        )

        self.assertEqual(
            self.api_request.test_cases.count(),
            2,
        )

    def test_test_case_can_have_multiple_assertions(self):
        Assertion.objects.create(
            test_case=self.test_case,
            assertion_type="status_equals",
            expected_value=200,
        )

        Assertion.objects.create(
            test_case=self.test_case,
            assertion_type="contains_text",
            expected_value="Laptop",
        )

        self.assertEqual(
            self.test_case.assertions.count(),
            2,
        )

    def test_deleting_api_request_deletes_related_test_cases_and_assertions(self):
        Assertion.objects.create(
            test_case=self.test_case,
            assertion_type="status_equals",
            expected_value=200,
        )

        test_case_id = self.test_case.id

        self.api_request.delete()

        self.assertFalse(
            APITestCase.objects.filter(id=test_case_id).exists()
        )

        self.assertFalse(
            Assertion.objects.filter(test_case_id=test_case_id).exists()
        )

    def test_json_path_exists_fails_with_invalid_json(self):
        assertion = Assertion(
            assertion_type="json_path_exists",
            expected_value=None,
            configuration={"json_path": "product.name"},
        )

        response = httpx.Response(
            200,
            content=b"Not a JSON response",
        )

        result = evaluate_assertion(assertion, response, 100)

        self.assertFalse(result["passed"])
        self.assertIn("invalid JSON", result["message"])



class AssertionManagementViewTests(TestCase):

    def setUp(self):
        User = get_user_model()

        self.user = User.objects.create_user(
            username="testuser",
            password="testpassword123",
        )

        self.other_user = User.objects.create_user(
            username="otheruser",
            password="otherpassword123",
        )

        self.workspace = Workspace.objects.create(
            owner=self.user,
            name="Test Workspace",
        )

        self.api_request = APIRequest.objects.create(
            workspace=self.workspace,
            name="Get Products",
            method="GET",
            url="https://example.com/api/products/",
        )

        self.test_case = APITestCase.objects.create(
            api_request=self.api_request,
            name="Product Verification",
        )

        self.assertion = Assertion.objects.create(
            test_case=self.test_case,
            assertion_type="status_equals",
            expected_value=200,
            configuration={},
        )

        self.client.login(
            username="testuser",
            password="testpassword123",
        )

    def get_edit_url(self):
        return reverse(
            "assertion-edit",
            kwargs={
                "workspace_id": self.workspace.id,
                "api_request_id": self.api_request.id,
                "test_case_id": self.test_case.id,
                "assertion_id": self.assertion.id,
            },
        )

    def get_delete_url(self):
        return reverse(
            "assertion-delete",
            kwargs={
                "workspace_id": self.workspace.id,
                "api_request_id": self.api_request.id,
                "test_case_id": self.test_case.id,
                "assertion_id": self.assertion.id,
            },
        )

    def test_edit_assertion_updates_values(self):
        response = self.client.post(
            self.get_edit_url(),
            {
                "assertion_type": "header_equals",
                "expected_value": "application/json",
                "header": "Content-Type",
                "json_path": "",
            },
        )

        self.assertEqual(response.status_code, 302)

        self.assertion.refresh_from_db()

        self.assertEqual(
            self.assertion.assertion_type,
            "header_equals",
        )
        self.assertEqual(
            self.assertion.expected_value,
            "application/json",
        )
        self.assertEqual(
            self.assertion.configuration,
            {"header": "Content-Type"},
        )

    def test_invalid_edit_does_not_update_assertion(self):
        response = self.client.post(
            self.get_edit_url(),
            {
                "assertion_type": "status_equals",
                "expected_value": "invalid-status",
                "header": "",
                "json_path": "",
            },
        )

        self.assertEqual(response.status_code, 200)

        self.assertion.refresh_from_db()

        self.assertEqual(
            self.assertion.assertion_type,
            "status_equals",
        )
        self.assertEqual(
            self.assertion.expected_value,
            200,
        )

    def test_delete_assertion_removes_it(self):
        response = self.client.post(
            self.get_delete_url()
        )

        self.assertEqual(response.status_code, 302)

        self.assertFalse(
            Assertion.objects.filter(
                pk=self.assertion.pk
            ).exists()
        )

    def test_delete_preserves_historical_assertion_result(self):
        run = Run.objects.create(
            api_request=self.api_request,
            request_snapshot={
                "name": "Get Products",
                "method": "GET",
                "url": "https://example.com/api/products/",
            },
            status_code=200,
            response_body="[]",
        )

        result = AssertionResult.objects.create(
            run=run,
            assertion=self.assertion,
            assertion_snapshot={
                "assertion_type": "status_equals",
                "expected_value": 200,
            },
            passed=True,
            expected_value=200,
            actual_value=200,
            message="Status comparison passed.",
        )

        response = self.client.post(
            self.get_delete_url()
        )

        self.assertEqual(response.status_code, 302)

        result.refresh_from_db()

        self.assertIsNone(result.assertion_id)

        self.assertEqual(
            result.assertion_snapshot["assertion_type"],
            "status_equals",
        )

        self.assertEqual(result.expected_value, 200)
        self.assertEqual(result.actual_value, 200)
        self.assertTrue(result.passed)

    def test_user_cannot_edit_another_users_assertion(self):
        other_workspace = Workspace.objects.create(
            owner=self.other_user,
            name="Other Workspace",
        )

        other_request = APIRequest.objects.create(
            workspace=other_workspace,
            name="Other Request",
            method="GET",
            url="https://example.com/api/other/",
        )

        other_test_case = APITestCase.objects.create(
            api_request=other_request,
            name="Other Test Case",
        )

        other_assertion = Assertion.objects.create(
            test_case=other_test_case,
            assertion_type="status_equals",
            expected_value=200,
            configuration={},
        )

        url = reverse(
            "assertion-edit",
            kwargs={
                "workspace_id": other_workspace.id,
                "api_request_id": other_request.id,
                "test_case_id": other_test_case.id,
                "assertion_id": other_assertion.id,
            },
        )

        response = self.client.post(
            url,
            {
                "assertion_type": "status_equals",
                "expected_value": "201",
            },
        )

        self.assertEqual(response.status_code, 404)

        other_assertion.refresh_from_db()

        self.assertEqual(
            other_assertion.expected_value,
            200,
        )

    def test_user_cannot_delete_another_users_assertion(self):
        other_workspace = Workspace.objects.create(
            owner=self.other_user,
            name="Other Workspace",
        )

        other_request = APIRequest.objects.create(
            workspace=other_workspace,
            name="Other Request",
            method="GET",
            url="https://example.com/api/other/",
        )

        other_test_case = APITestCase.objects.create(
            api_request=other_request,
            name="Other Test Case",
        )

        other_assertion = Assertion.objects.create(
            test_case=other_test_case,
            assertion_type="status_equals",
            expected_value=200,
            configuration={},
        )

        url = reverse(
            "assertion-delete",
            kwargs={
                "workspace_id": other_workspace.id,
                "api_request_id": other_request.id,
                "test_case_id": other_test_case.id,
                "assertion_id": other_assertion.id,
            },
        )

        response = self.client.post(url)

        self.assertEqual(response.status_code, 404)

        self.assertTrue(
            Assertion.objects.filter(
                pk=other_assertion.pk
            ).exists()
        )
