from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from accounts.models import User
from accounts.permissions import role_required

from .forms import InterviewForm
from .models import Interview


@login_required
def interview_list(request):
    interviews = Interview.objects.select_related("alumni", "booked_by").all()
    return render(request, "interviews/list.html", {
        "interviews": interviews,
        "can_create": request.user.role == User.Role.ALUMNI,
    })


@role_required("alumni")
def interview_create(request):
    if request.method == "POST":
        form = InterviewForm(request.POST)
        if form.is_valid():
            interview = form.save(commit=False)
            interview.alumni = request.user
            interview.save()
            messages.success(request, "Interview slot created.")
            return redirect("interviews:mine")
    else:
        form = InterviewForm()
    return render(request, "interviews/create.html", {"form": form})


@role_required("alumni")
def interview_mine(request):
    interviews = Interview.objects.filter(alumni=request.user).select_related("booked_by")
    return render(request, "interviews/mine.html", {"interviews": interviews})


@role_required("student")
def interview_bookings(request):
    interviews = Interview.objects.filter(booked_by=request.user).select_related("alumni")
    return render(request, "interviews/bookings.html", {"interviews": interviews})


@role_required("student")
def interview_book(request, pk):
    interview = get_object_or_404(Interview, pk=pk)
    if interview.status == Interview.Status.FILLED:
        messages.error(request, "That slot is already booked.")
    else:
        interview.book(request.user)
        messages.success(request, f"Booked! Meeting link: {interview.meeting_link}")
    return redirect("interviews:list")


@role_required("alumni")
def interview_delete(request, pk):
    interview = get_object_or_404(Interview, pk=pk, alumni=request.user)
    if request.method == "POST":
        interview.delete()
        messages.info(request, "Interview slot deleted.")
    return redirect("interviews:mine")
