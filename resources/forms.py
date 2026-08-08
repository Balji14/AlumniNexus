from django import forms

from .models import MAX_FILE_SIZE_BYTES, Resource


class ResourceForm(forms.ModelForm):
    class Meta:
        model = Resource
        fields = ("branch", "subject", "book_name", "file")
        widgets = {
            "branch": forms.TextInput(attrs={"class": "form-control"}),
            "subject": forms.TextInput(attrs={"class": "form-control"}),
            "book_name": forms.TextInput(attrs={"class": "form-control"}),
            "file": forms.ClearableFileInput(attrs={"class": "form-control"}),
        }

    def clean_file(self):
        file = self.cleaned_data["file"]
        if file.size > MAX_FILE_SIZE_BYTES:
            raise forms.ValidationError("File must be smaller than 20MB.")
        return file
