import httpx
from types import SimpleNamespace
from django.test import SimpleTestCase
from unittest.mock import patch
from .services import execute_request
import socket


class ExecuteRequestTests(SimpleTestCase):

    def test_execute_request_sends_correct_configuration(self):
        captured = {}

        def mock_handler(request):
            captured["method"] = request.method
            captured["url"] = str(request.url)
            captured["headers"] = request.headers
            captured["body"] = request.content

            return httpx.Response(
                200,
                json={"message": "Success"}
            )

        transport = httpx.MockTransport(mock_handler)

        api_request = SimpleNamespace(
            method="POST",
            url="https://example.com/api/products/",
            headers={"Authorization": "Bearer test-token"},
            query_params={"page": "1"},
            body_type="json",
            body='{"name": "Laptop"}',
        )

        with httpx.Client(transport=transport) as client:
            response = execute_request(
                api_request,
                client=client
            )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {"message": "Success"}
        )

        self.assertEqual(captured["method"], "POST")
        self.assertIn("page=1", captured["url"])
        self.assertEqual(
            captured["body"],
            b'{"name": "Laptop"}'
        )
        self.assertEqual(
            captured["headers"]["Authorization"],
            "Bearer test-token"
        )


    def test_get_request_without_body(self):
        captured = {}

        def mock_handler(request):
            captured["method"] = request.method
            captured["body"] = request.content

            return httpx.Response(
                200,
                json={"products": []}
            )

        transport = httpx.MockTransport(mock_handler)

        api_request = SimpleNamespace(
            method="GET",
            url="https://example.com/api/products/",
            headers={},
            query_params={},
            body_type="none",
            body="",
        )

        with httpx.Client(transport=transport) as client:
            response = execute_request(
                api_request,
                client=client
            )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(captured["method"], "GET")
        self.assertEqual(captured["body"], b"")
        self.assertEqual(response.json(), {"products": []})


    def test_http_error_response_is_returned(self):
        def mock_handler(request):
            return httpx.Response(
                404,
                json={"error": "Product not found"}
            )

        transport = httpx.MockTransport(mock_handler)

        api_request = SimpleNamespace(
            method="GET",
            url="https://example.com/api/products/999/",
            headers={},
            query_params={},
            body_type="none",
            body="",
        )

        with httpx.Client(transport=transport) as client:
            response = execute_request(
                api_request,
                client=client
            )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(
            response.json(),
            {"error": "Product not found"}
        )


    def test_connection_error_is_propagated(self):
        def mock_handler(request):
            raise httpx.ConnectError(
                "Connection failed",
                request=request
            )

        transport = httpx.MockTransport(mock_handler)

        api_request = SimpleNamespace(
            method="GET",
            url="https://example.com/api/products/",
            headers={},
            query_params={},
            body_type="none",
            body="",
        )

        with httpx.Client(transport=transport) as client:
            with self.assertRaises(httpx.ConnectError):
                execute_request(
                    api_request,
                    client=client
                )


    def test_timeout_error_is_propagated(self):
        def mock_handler(request):
            raise httpx.ReadTimeout(
                "Request timed out",
                request=request
            )

        transport = httpx.MockTransport(mock_handler)

        api_request = SimpleNamespace(
            method="GET",
            url="https://example.com/api/products/",
            headers={},
            query_params={},
            body_type="none",
            body="",
        )

        with httpx.Client(transport=transport) as client:
            with self.assertRaises(httpx.ReadTimeout):
                execute_request(
                    api_request,
                    client=client
                )


    def test_supported_http_methods(self):
        methods_to_test = ["PUT", "PATCH", "DELETE"]

        for method in methods_to_test:
            with self.subTest(method=method):
                captured = {}

                def mock_handler(request):
                    captured["method"] = request.method
                    return httpx.Response(200)

                transport = httpx.MockTransport(mock_handler)

                api_request = SimpleNamespace(
                    method=method,
                    url="https://example.com/api/products/1/",
                    headers={},
                    query_params={},
                    body_type="none",
                    body="",
                )

                with httpx.Client(transport=transport) as client:
                    response = execute_request(
                        api_request,
                        client=client
                    )

                self.assertEqual(response.status_code, 200)
                self.assertEqual(captured["method"], method)


    def test_plain_text_body_is_sent(self):
        captured = {}

        def mock_handler(request):
            captured["body"] = request.content
            return httpx.Response(200)

        transport = httpx.MockTransport(mock_handler)

        api_request = SimpleNamespace(
            method="POST",
            url="https://example.com/api/messages/",
            headers={"Content-Type": "text/plain"},
            query_params={},
            body_type="text",
            body="Hello from TestPilot",
        )

        with httpx.Client(transport=transport) as client:
            response = execute_request(
                api_request,
                client=client
            )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            captured["body"],
            b"Hello from TestPilot"
        )




class UnsafeURLTests(SimpleTestCase):

    def setUp(self):
        self.api_request = SimpleNamespace(
            method="GET",
            url="https://example.com/api/products/",
            headers={},
            query_params={},
            body_type="none",
            body="",
        )

    def test_localhost_url_is_rejected(self):
        self.api_request.url = "http://localhost:8000/"

        with self.assertRaises(ValueError):
            execute_request(self.api_request)

    def test_private_ip_url_is_rejected(self):
        self.api_request.url = "http://192.168.1.1/"

        with self.assertRaises(ValueError):
            execute_request(self.api_request)

    def test_unsupported_url_scheme_is_rejected(self):
        self.api_request.url = "file:///etc/passwd"

        with self.assertRaises(ValueError):
            execute_request(self.api_request)

    @patch("api_requests.services.socket.getaddrinfo")
    def test_hostname_resolving_to_private_ip_is_rejected(
        self, mock_dns
    ):
        mock_dns.return_value = [
            (
                socket.AF_INET,
                socket.SOCK_STREAM,
                6,
                "",
                ("127.0.0.1", 443),
            )
        ]

        with self.assertRaises(ValueError):
            execute_request(self.api_request)

    @patch("api_requests.services.socket.getaddrinfo")
    def test_hostname_with_mixed_public_and_private_ips_is_rejected(
        self, mock_dns
    ):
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
    def test_hostname_with_no_dns_results_is_rejected(
        self, mock_dns
    ):
        mock_dns.return_value = []

        with self.assertRaises(ValueError):
            execute_request(self.api_request)

    @patch("api_requests.services.socket.getaddrinfo")
    def test_redirect_response_is_not_followed(self, mock_dns):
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
                302,
                headers={
                    "Location": "https://example.org/redirected"
                },
            )

        transport = httpx.MockTransport(mock_handler)

        with httpx.Client(transport=transport) as client:
            response = execute_request(
                self.api_request,
                client=client,
            )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(
            response.headers["location"],
            "https://example.org/redirected",
        )

    @patch("api_requests.services.socket.getaddrinfo")
    def test_redirect_to_private_destination_is_not_followed(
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
                302,
                headers={
                    "Location": "http://127.0.0.1/admin"
                },
            )

        transport = httpx.MockTransport(mock_handler)

        with httpx.Client(transport=transport) as client:
            response = execute_request(
                self.api_request,
                client=client,
            )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(
            response.headers["location"],
            "http://127.0.0.1/admin",
        )


    def test_cloud_metadata_ip_is_rejected(self):
        self.api_request.url = "http://169.254.169.254/latest/meta-data/"

        with self.assertRaises(ValueError):
            execute_request(self.api_request)


    @patch("api_requests.services.socket.getaddrinfo")
    def test_dns_resolution_failure_is_rejected(self, mock_dns):
        mock_dns.side_effect = socket.gaierror("DNS resolution failed")

        with self.assertRaises(ValueError):
            execute_request(self.api_request)