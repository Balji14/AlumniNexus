from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from accounts.models import User


def home(request):
    if request.user.is_authenticated:
        return redirect("core:dashboard")
    return render(request, "core/home.html")


def about(request):
    return render(request, "core/about.html")


@login_required
def dashboard(request):
    role = request.user.role
    if role == User.Role.STUDENT:
        return redirect("core:student_dashboard")
    if role == User.Role.ALUMNI:
        return redirect("core:alumni_dashboard")
    if role == User.Role.ADMIN:
        return redirect("adminpanel:dashboard")
    return redirect("core:home")


@login_required
def student_dashboard(request):
    return render(request, "core/student_dashboard.html")


@login_required
def alumni_dashboard(request):
    return render(request, "core/alumni_dashboard.html")


def handler403(request, exception=None):
    return render(request, "403.html", status=403)


def handler404(request, exception=None):
    return render(request, "404.html", status=404)


def handler500(request):
    return render(request, "500.html", status=500)
