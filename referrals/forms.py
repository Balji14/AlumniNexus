from django import forms

from .models import Referral


class ReferralForm(forms.ModelForm):
    class Meta:
        model = Referral
        fields = ("company", "role_title", "link", "location", "job_type", "deadline", "description", "file")
        widgets = {
            "company": forms.TextInput(attrs={"class": "form-control"}),
            "role_title": forms.TextInput(attrs={"class": "form-control"}),
            "link": forms.URLInput(attrs={"class": "form-control"}),
            "location": forms.TextInput(attrs={"class": "form-control"}),
            "job_type": forms.Select(attrs={"class": "form-select"}),
            "deadline": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 4}),
            "file": forms.ClearableFileInput(attrs={"class": "form-control"}),
        }
