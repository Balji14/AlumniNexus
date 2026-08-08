from django.contrib.auth.forms import AuthenticationForm, PasswordChangeForm, UserCreationForm
from django import forms

from .models import User

TEXT_INPUT = forms.TextInput(attrs={"class": "form-control"})


class RegisterForm(UserCreationForm):
    # Admin accounts are never self-registerable — only promoted via the admin
    # dashboard or created with `createsuperuser`.
    role = forms.ChoiceField(
        choices=[(User.Role.STUDENT, "Student"), (User.Role.ALUMNI, "Alumni")],
        widget=forms.Select(attrs={"class": "form-select"}),
    )

    class Meta:
        model = User
        fields = ("name", "email", "phone", "role", "password1", "password2")
        widgets = {
            "name": TEXT_INPUT,
            "email": forms.EmailInput(attrs={"class": "form-control"}),
            "phone": TEXT_INPUT,
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["password1"].widget.attrs.update({"class": "form-control"})
        self.fields["password2"].widget.attrs.update({"class": "form-control"})

    def clean_phone(self):
        phone = self.cleaned_data.get("phone")
        return phone or None


class EmailAuthenticationForm(AuthenticationForm):
    username = forms.EmailField(
        label="Email",
        widget=forms.EmailInput(attrs={"class": "form-control", "autofocus": True}),
    )
    password = forms.CharField(
        label="Password",
        strip=False,
        widget=forms.PasswordInput(attrs={"class": "form-control"}),
    )


class StyledPasswordChangeForm(PasswordChangeForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({"class": "form-control"})


class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ("name", "phone", "image", "batch", "company", "skills", "bio")
        widgets = {
            "name": TEXT_INPUT,
            "phone": TEXT_INPUT,
            "image": forms.ClearableFileInput(attrs={"class": "form-control"}),
            "batch": TEXT_INPUT,
            "company": TEXT_INPUT,
            "skills": TEXT_INPUT,
            "bio": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Batch/company/skills/bio only make sense for alumni — drop them from
        # the student/admin edit form entirely rather than just hiding them.
        if self.instance.role != User.Role.ALUMNI:
            for field in ("batch", "company", "skills", "bio"):
                del self.fields[field]

    def clean_phone(self):
        phone = self.cleaned_data.get("phone")
        return phone or None
