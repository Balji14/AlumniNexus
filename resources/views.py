from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from accounts.permissions import role_required

from .forms import ResourceForm
from .models import Resource


@login_required
def resource_list(request):
    resources = Resource.objects.select_related("uploaded_by").all()

    branch = request.GET.get("branch", "").strip()
    subject = request.GET.get("subject", "").strip()
    if branch:
        resources = resources.filter(branch__icontains=branch)
    if subject:
        resources = resources.filter(subject__icontains=subject)

    can_upload = request.user.role in ("alumni", "admin")
    return render(request, "resources/list.html", {
        "resources": resources,
        "branch": branch,
        "subject": subject,
        "can_upload": can_upload,
    })


@role_required("alumni", "admin")
def resource_upload(request):
    if request.method == "POST":
        form = ResourceForm(request.POST, request.FILES)
        if form.is_valid():
            resource = form.save(commit=False)
            resource.uploaded_by = request.user
            resource.save()
            messages.success(request, "Resource uploaded.")
            return redirect("resources:list")
    else:
        form = ResourceForm()
    return render(request, "resources/upload.html", {"form": form})
