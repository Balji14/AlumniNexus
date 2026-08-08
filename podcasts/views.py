from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render

from accounts.models import User
from accounts.permissions import role_required

from .forms import PodcastForm
from .models import Podcast


@login_required
def podcast_list(request):
    podcasts = Podcast.objects.filter(is_public=True).select_related("alumni")
    return render(request, "podcasts/list.html", {
        "podcasts": podcasts,
        "can_upload": request.user.role == User.Role.ALUMNI,
    })


@role_required("alumni")
def podcast_mine(request):
    podcasts = Podcast.objects.filter(alumni=request.user)
    return render(request, "podcasts/mine.html", {"podcasts": podcasts})


@role_required("alumni")
def podcast_upload(request):
    if request.method == "POST":
        form = PodcastForm(request.POST, request.FILES)
        if form.is_valid():
            podcast = form.save(commit=False)
            podcast.alumni = request.user
            podcast.save()
            messages.success(request, "Podcast uploaded.")
            return redirect("podcasts:mine")
    else:
        form = PodcastForm()
    return render(request, "podcasts/upload.html", {"form": form})


@login_required
def podcast_delete(request, pk):
    podcast = get_object_or_404(Podcast, pk=pk)
    if podcast.alumni_id != request.user.id and request.user.role != User.Role.ADMIN:
        raise PermissionDenied("You can only delete your own podcasts.")
    if request.method == "POST":
        podcast.audio.delete(save=False)
        podcast.delete()
        messages.info(request, "Podcast deleted.")
    return redirect("podcasts:mine" if request.user.role == User.Role.ALUMNI else "podcasts:list")
