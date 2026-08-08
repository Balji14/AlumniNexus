from django import forms

from .models import CompanyReview, InterviewExperience, SuccessStory


class CompanyReviewForm(forms.ModelForm):
    class Meta:
        model = CompanyReview
        fields = ("company", "rating", "review")
        widgets = {
            "company": forms.TextInput(attrs={"class": "form-control"}),
            "rating": forms.Select(attrs={"class": "form-select"}, choices=[(i, i) for i in range(1, 6)]),
            "review": forms.Textarea(attrs={"class": "form-control", "rows": 4}),
        }


class SuccessStoryForm(forms.ModelForm):
    class Meta:
        model = SuccessStory
        fields = ("title", "story")
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control"}),
            "story": forms.Textarea(attrs={"class": "form-control", "rows": 5}),
        }


class InterviewExperienceForm(forms.ModelForm):
    class Meta:
        model = InterviewExperience
        fields = ("title", "company", "content")
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control"}),
            "company": forms.TextInput(attrs={"class": "form-control"}),
            "content": forms.Textarea(attrs={"class": "form-control", "rows": 5}),
        }
