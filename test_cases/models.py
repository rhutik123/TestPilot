
from django.db import models
from django.core.exceptions import ValidationError
from api_requests.models import APIRequest


class TestCase(models.Model):
    api_request = models.ForeignKey(
        APIRequest,
        on_delete=models.CASCADE,
        related_name="test_cases",
    )

    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]

    def __str__(self):
        return self.name


class Assertion(models.Model):

    class AssertionType(models.TextChoices):
        STATUS_EQUALS = "status_equals", "Status equals"
        HEADER_EXISTS = "header_exists", "Header exists"
        HEADER_EQUALS = "header_equals", "Header equals"
        JSON_PATH_EXISTS = "json_path_exists", "JSON path exists"
        JSON_PATH_EQUALS = "json_path_equals", "JSON path equals"
        CONTAINS_TEXT = "contains_text", "Contains text"
        RESPONSE_TIME_LESS_THAN = (
            "response_time_less_than",
            "Response time less than",
        )

    test_case = models.ForeignKey(
        TestCase,
        on_delete=models.CASCADE,
        related_name="assertions",
        null=True,
        blank=True,
    )

    assertion_type = models.CharField(
        max_length=50,
        choices=AssertionType.choices,
    )

    expected_value = models.JSONField()
    configuration = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return self.get_assertion_type_display()

    def clean(self):
        valid_types = [
            choice[0] for choice in self.AssertionType.choices
        ]

        if self.assertion_type not in valid_types:
            raise ValidationError({
                "assertion_type": "Invalid assertion type."
            })

        if not isinstance(self.configuration, dict):
            raise ValidationError({
                "configuration": "Configuration must be a JSON object."
            })

        if self.assertion_type == self.AssertionType.STATUS_EQUALS:
            if (
                isinstance(self.expected_value, bool)
                or not isinstance(self.expected_value, int)
                or not 100 <= self.expected_value <= 599
            ):
                raise ValidationError({
                    "expected_value": (
                        "Status code must be an integer between 100 and 599."
                    )
                })

        elif self.assertion_type in [
            self.AssertionType.HEADER_EQUALS,
            self.AssertionType.CONTAINS_TEXT,
        ]:
            if not isinstance(self.expected_value, str):
                raise ValidationError({
                    "expected_value": "Expected value must be a string."
                })

        elif self.assertion_type == self.AssertionType.RESPONSE_TIME_LESS_THAN:
            if (
                isinstance(self.expected_value, bool)
                or not isinstance(self.expected_value, (int, float))
                or self.expected_value < 0
            ):
                raise ValidationError({
                    "expected_value": (
                        "Response time must be a non-negative number."
                    )
                })
