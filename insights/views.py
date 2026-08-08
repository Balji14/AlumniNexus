from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import redirect, render

from accounts.models import User
from accounts.permissions import role_required

from .forms import CompanyReviewForm, InterviewExperienceForm, SuccessStoryForm
from .models import CompanyReview, InterviewExperience, SuccessStory


def _visible_to(request, queryset):
    """Students see verified-only; alumni see verified + their own pending; admin sees all."""
    if request.user.role == User.Role.STUDENT:
        return queryset.filter(verified=True)
    if request.user.role == User.Role.ALUMNI:
        return queryset.filter(Q(verified=True) | Q(posted_by=request.user))
    return queryset


@login_required
def review_list(request):
    reviews = _visible_to(request, CompanyReview.objects.select_related("posted_by"))
    return render(request, "insights/review_list.html", {
        "reviews": reviews,
        "can_post": request.user.role == User.Role.ALUMNI,
    })


@role_required("alumni")
def review_post(request):
    if request.method == "POST":
        form = CompanyReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.posted_by = request.user
            review.save()
            messages.success(request, "Review submitted — it will appear once verified.")
            return redirect("insights:review_list")
    else:
        form = CompanyReviewForm()
    return render(request, "insights/review_post.html", {"form": form})


@login_required
def story_list(request):
    stories = _visible_to(request, SuccessStory.objects.select_related("posted_by"))
    return render(request, "insights/story_list.html", {
        "stories": stories,
        "can_post": request.user.role == User.Role.ALUMNI,
    })


@role_required("alumni")
def story_post(request):
    if request.method == "POST":
        form = SuccessStoryForm(request.POST)
        if form.is_valid():
            story = form.save(commit=False)
            story.posted_by = request.user
            story.save()
            messages.success(request, "Story submitted — it will appear once verified.")
            return redirect("insights:story_list")
    else:
        form = SuccessStoryForm()
    return render(request, "insights/story_post.html", {"form": form})


@login_required
def experience_list(request):
    experiences = _visible_to(request, InterviewExperience.objects.select_related("posted_by"))
    return render(request, "insights/experience_list.html", {
        "experiences": experiences,
        "can_post": request.user.role == User.Role.ALUMNI,
    })


@role_required("alumni")
def experience_post(request):
    if request.method == "POST":
        form = InterviewExperienceForm(request.POST)
        if form.is_valid():
            experience = form.save(commit=False)
            experience.posted_by = request.user
            experience.save()
            messages.success(request, "Experience submitted — it will appear once verified.")
            return redirect("insights:experience_list")
    else:
        form = InterviewExperienceForm()
    return render(request, "insights/experience_post.html", {"form": form})
