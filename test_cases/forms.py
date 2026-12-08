from django import forms
from .models import TestCase
import json
from .models import Assertion


class TestCaseForm(forms.ModelForm):
    class Meta:
        model = TestCase
        fields = ["name", "description"]

        widgets = {
            "name": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Enter test case name",
                }
            ),
            "description": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 3,
                    "placeholder": "Describe what this test case verifies",
                }
            ),
        }

class AssertionForm(forms.Form):
    assertion_type = forms.ChoiceField(
        choices=Assertion.AssertionType.choices,
        widget=forms.Select(attrs={"class": "form-select"}),
        label="Assertion Type",
    )

    expected_value = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={"class": "form-control"}),
        label="Expected Value",
    )

    header = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "Example: Content-Type",
        }),
        label="Header Name",
    )

    json_path = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "Example: data.id",
        }),
        label="JSON Path",
    )

    def clean(self):
        cleaned_data = super().clean()

        assertion_type = cleaned_data.get("assertion_type")
        expected_value = cleaned_data.get("expected_value", "").strip()
        header = cleaned_data.get("header", "").strip()
        json_path = cleaned_data.get("json_path", "").strip()

        configuration = {}

        if assertion_type == Assertion.AssertionType.STATUS_EQUALS:
            try:
                expected_value = int(expected_value)
            except (ValueError, TypeError):
                self.add_error(
                    "expected_value",
                    "Enter a valid HTTP status code.",
                )
                return cleaned_data

            if not 100 <= expected_value <= 599:
                self.add_error(
                    "expected_value",
                    "Status code must be between 100 and 599.",
                )

        elif assertion_type == Assertion.AssertionType.HEADER_EXISTS:
            if not header:
                self.add_error("header", "Enter a header name.")
            configuration = {"header": header}
            expected_value = True

        elif assertion_type == Assertion.AssertionType.HEADER_EQUALS:
            if not header:
                self.add_error("header", "Enter a header name.")
            if not expected_value:
                self.add_error(
                    "expected_value",
                    "Enter the expected header value.",
                )
            configuration = {"header": header}

        elif assertion_type == Assertion.AssertionType.JSON_PATH_EXISTS:
            if not json_path:
                self.add_error("json_path", "Enter a JSON path.")
            configuration = {"json_path": json_path}
            expected_value = True

        elif assertion_type == Assertion.AssertionType.JSON_PATH_EQUALS:
            if not json_path:
                self.add_error("json_path", "Enter a JSON path.")

            if not expected_value:
                self.add_error(
                    "expected_value",
                    "Enter the expected JSON value.",
                )
            else:
                try:
                    expected_value = json.loads(expected_value)
                except json.JSONDecodeError:
                    self.add_error(
                        "expected_value",
                        'Enter valid JSON. For text, use double quotes, e.g. "Laptop".',
                    )

            configuration = {"json_path": json_path}

        elif assertion_type == Assertion.AssertionType.CONTAINS_TEXT:
            if not expected_value:
                self.add_error(
                    "expected_value",
                    "Enter the text to search for.",
                )

        elif assertion_type == Assertion.AssertionType.RESPONSE_TIME_LESS_THAN:
            try:
                expected_value = float(expected_value)
            except (ValueError, TypeError):
                self.add_error(
                    "expected_value",
                    "Enter a valid response time in milliseconds.",
                )
                return cleaned_data

            if expected_value < 0:
                self.add_error(
                    "expected_value",
                    "Response time cannot be negative.",
                )

        cleaned_data["expected_value"] = expected_value
        cleaned_data["configuration"] = configuration

        return cleaned_data
