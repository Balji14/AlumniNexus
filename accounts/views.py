from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import (
    LoginView,
    LogoutView,
    PasswordChangeDoneView,
    PasswordChangeView,
)
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.generic import CreateView

from accounts.permissions import role_required
from insights.models import CompanyReview, InterviewExperience, SuccessStory

from .forms import EmailAuthenticationForm, ProfileForm, RegisterForm, StyledPasswordChangeForm
from .models import User


class RegisterView(CreateView):
    form_class = RegisterForm
    template_name = "accounts/register.html"
    success_url = reverse_lazy("core:dashboard")

    def form_valid(self, form):
        response = super().form_valid(form)
        login(self.request, self.object)
        messages.success(self.request, "Welcome to AlumniNexus!")
        return response


class EmailLoginView(LoginView):
    form_class = EmailAuthenticationForm
    template_name = "accounts/login.html"


class AccountLogoutView(LogoutView):
    next_page = "core:home"


@login_required
def profile_view(request):
    return render(request, "accounts/profile.html", {"profile_user": request.user})


@login_required
def profile_edit(request):
    if request.method == "POST":
        form = ProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated.")
            return redirect("accounts:profile")
    else:
        form = ProfileForm(instance=request.user)
    return render(request, "accounts/profile_edit.html", {"form": form})


@login_required
def profile_delete(request):
    if request.method == "POST":
        user = request.user
        logout(request)
        user.delete()
        messages.info(request, "Your account has been deleted.")
        return redirect("core:home")
    return render(request, "accounts/profile_confirm_delete.html")


class AccountPasswordChangeView(PasswordChangeView):
    form_class = StyledPasswordChangeForm
    template_name = "accounts/password_change.html"
    success_url = reverse_lazy("accounts:password_change_done")


class AccountPasswordChangeDoneView(PasswordChangeDoneView):
    template_name = "accounts/password_change_done.html"


@role_required("student")
def alumni_directory(request):
    query = request.GET.get("q", "").strip()
    alumni = User.objects.filter(role=User.Role.ALUMNI)
    if query:
        alumni = alumni.filter(
            Q(name__icontains=query) | Q(company__icontains=query) | Q(skills__icontains=query)
        )
    return render(request, "accounts/directory.html", {"alumni": alumni, "query": query})


@role_required("student")
def alumni_detail(request, pk):
    alumni = get_object_or_404(User, pk=pk, role=User.Role.ALUMNI)
    return render(request, "accounts/alumni_detail.html", {
        "alumni": alumni,
        "stories": SuccessStory.objects.filter(posted_by=alumni, verified=True),
        "experiences": InterviewExperience.objects.filter(posted_by=alumni, verified=True),
        "reviews": CompanyReview.objects.filter(posted_by=alumni, verified=True),
    })
