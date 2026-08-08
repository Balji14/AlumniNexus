from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from accounts.models import User
from accounts.permissions import role_required
from insights.models import CompanyReview, InterviewExperience, SuccessStory
from interviews.models import Interview
from podcasts.models import Podcast
from referrals.models import Referral
from resources.models import Resource


@role_required("admin")
def dashboard(request):
    stats = {
        "total_users": User.objects.count(),
        "students": User.objects.filter(role=User.Role.STUDENT).count(),
        "alumni": User.objects.filter(role=User.Role.ALUMNI).count(),
        "admins": User.objects.filter(role=User.Role.ADMIN).count(),
        "pending_count": (
            Referral.objects.filter(verified=False).count()
            + CompanyReview.objects.filter(verified=False).count()
            + SuccessStory.objects.filter(verified=False).count()
            + InterviewExperience.objects.filter(verified=False).count()
        ),
    }
    return render(request, "adminpanel/dashboard.html", {"stats": stats})


@role_required("admin")
def analytics(request):
    stats = {
        "students": User.objects.filter(role=User.Role.STUDENT).count(),
        "alumni": User.objects.filter(role=User.Role.ALUMNI).count(),
        "admins": User.objects.filter(role=User.Role.ADMIN).count(),
        "referrals": Referral.objects.count(),
        "verified_referrals": Referral.objects.filter(verified=True).count(),
        "resources": Resource.objects.count(),
        "interviews": Interview.objects.count(),
        "filled_interviews": Interview.objects.filter(status=Interview.Status.FILLED).count(),
        "podcasts": Podcast.objects.count(),
        "reviews": CompanyReview.objects.count(),
        "stories": SuccessStory.objects.count(),
        "experiences": InterviewExperience.objects.count(),
    }
    return render(request, "adminpanel/analytics.html", {"stats": stats})


@role_required("admin")
def user_list(request):
    query = request.GET.get("q", "").strip()
    role_filter = request.GET.get("role", "")

    users = User.objects.all().order_by("name")
    if query:
        users = users.filter(name__icontains=query) | users.filter(email__icontains=query)
    if role_filter:
        users = users.filter(role=role_filter)

    return render(request, "adminpanel/user_list.html", {
        "users": users,
        "query": query,
        "role_filter": role_filter,
        "roles": User.Role.choices,
    })


@role_required("admin")
def user_toggle_active(request, pk):
    target = get_object_or_404(User, pk=pk)
    if request.method == "POST" and target.id != request.user.id:
        target.is_active = not target.is_active
        target.save(update_fields=["is_active"])
        messages.success(request, f"{target.name} is now {'active' if target.is_active else 'inactive'}.")
    return redirect("adminpanel:user_list")


@role_required("admin")
def role_conversion(request):
    users = User.objects.exclude(pk=request.user.pk).order_by("name")
    return render(request, "adminpanel/role_conversion.html", {"users": users, "roles": User.Role.choices})


@role_required("admin")
def user_change_role(request, pk):
    target = get_object_or_404(User, pk=pk)
    new_role = request.POST.get("role")
    if request.method == "POST" and new_role in dict(User.Role.choices) and target.id != request.user.id:
        target.role = new_role
        target.save(update_fields=["role", "is_staff"])
        messages.success(request, f"{target.name}'s role is now {target.get_role_display()}.")
    return redirect("adminpanel:role_conversion")


@role_required("admin")
def content_moderation(request):
    return render(request, "adminpanel/content_moderation.html", {
        "referrals": Referral.objects.select_related("posted_by").order_by("verified", "-created_at"),
        "reviews": CompanyReview.objects.select_related("posted_by").order_by("verified", "-created_at"),
        "stories": SuccessStory.objects.select_related("posted_by").order_by("verified", "-created_at"),
        "experiences": InterviewExperience.objects.select_related("posted_by").order_by("verified", "-created_at"),
        "resources": Resource.objects.select_related("uploaded_by").order_by("-created_at"),
        "podcasts": Podcast.objects.select_related("alumni").order_by("-created_at"),
    })


@role_required("admin")
def referral_verify(request, pk):
    referral = get_object_or_404(Referral, pk=pk)
    if request.method == "POST":
        referral.verified = True
        referral.save(update_fields=["verified"])
        messages.success(request, "Referral verified.")
    return redirect("adminpanel:content_moderation")


@role_required("admin")
def referral_delete(request, pk):
    referral = get_object_or_404(Referral, pk=pk)
    if request.method == "POST":
        referral.delete()
        messages.info(request, "Referral removed.")
    return redirect("adminpanel:content_moderation")


@role_required("admin")
def resource_delete(request, pk):
    resource = get_object_or_404(Resource, pk=pk)
    if request.method == "POST":
        resource.file.delete(save=False)
        resource.delete()
        messages.info(request, "Resource removed.")
    return redirect("adminpanel:content_moderation")


@role_required("admin")
def podcast_delete(request, pk):
    podcast = get_object_or_404(Podcast, pk=pk)
    if request.method == "POST":
        podcast.audio.delete(save=False)
        podcast.delete()
        messages.info(request, "Podcast removed.")
    return redirect("adminpanel:content_moderation")


@role_required("admin")
def review_verify(request, pk):
    review = get_object_or_404(CompanyReview, pk=pk)
    if request.method == "POST":
        review.verified = True
        review.save(update_fields=["verified"])
        messages.success(request, "Review verified.")
    return redirect("adminpanel:content_moderation")


@role_required("admin")
def review_delete(request, pk):
    review = get_object_or_404(CompanyReview, pk=pk)
    if request.method == "POST":
        review.delete()
        messages.info(request, "Review removed.")
    return redirect("adminpanel:content_moderation")


@role_required("admin")
def story_verify(request, pk):
    story = get_object_or_404(SuccessStory, pk=pk)
    if request.method == "POST":
        story.verified = True
        story.save(update_fields=["verified"])
        messages.success(request, "Story verified.")
    return redirect("adminpanel:content_moderation")


@role_required("admin")
def story_delete(request, pk):
    story = get_object_or_404(SuccessStory, pk=pk)
    if request.method == "POST":
        story.delete()
        messages.info(request, "Story removed.")
    return redirect("adminpanel:content_moderation")


@role_required("admin")
def experience_verify(request, pk):
    experience = get_object_or_404(InterviewExperience, pk=pk)
    if request.method == "POST":
        experience.verified = True
        experience.save(update_fields=["verified"])
        messages.success(request, "Experience verified.")
    return redirect("adminpanel:content_moderation")


@role_required("admin")
def experience_delete(request, pk):
    experience = get_object_or_404(InterviewExperience, pk=pk)
    if request.method == "POST":
        experience.delete()
        messages.info(request, "Experience removed.")
    return redirect("adminpanel:content_moderation")
