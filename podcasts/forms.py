from django import forms

from .models import Podcast


class PodcastForm(forms.ModelForm):
    class Meta:
        model = Podcast
        fields = ("title", "description", "audio", "transcript", "is_public")
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "audio": forms.ClearableFileInput(attrs={"class": "form-control"}),
            "transcript": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "is_public": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }
