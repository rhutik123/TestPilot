from django import forms

from .models import Collection

class CollectionForm(forms.ModelForm):
    class Meta:
        model = Collection
        fields = ["name", "description"]

        widgets = {
            "name" : forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder":"Enter collection name",
                }
            ),
            "description": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 3,
                    "placeholder": "Describe this collection",
                }
            ),
        }