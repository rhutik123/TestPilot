
from django import forms

from .models import APIRequest


class APIRequestForm(forms.ModelForm):
    class Meta:
        model = APIRequest

        fields = [
            "name",
            "method",
            "url",
            "headers",
            "query_params",
            "body_type",
            "body",
        ]

        widgets = {
            "name": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "e.g. Get all products",
            }),

            "method": forms.Select(attrs={
                "class": "form-select",
            }),

            "url": forms.URLInput(attrs={
                "class": "form-control",
                "placeholder": "https://example.com/api/",
            }),

            "headers": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 4,
                "placeholder": '{"Authorization": "Bearer token"}',
            }),

            "query_params": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 4,
                "placeholder": '{"page": 1, "limit": 10}',
            }),

            "body_type": forms.Select(attrs={
                "class": "form-select",
            }),

            "body": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 6,
                "placeholder": '{"name": "Laptop", "price": 50000}',
            }),
        }
