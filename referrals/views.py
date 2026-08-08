from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import redirect, render

from accounts.models import User
from accounts.permissions import role_required

from .forms import ReferralForm
from .models import Referral


@login_required
def referral_list(request):
    if request.user.role == User.Role.STUDENT:
        referrals = Referral.objects.filter(verified=True)
    elif request.user.role == User.Role.ALUMNI:
        referrals = Referral.objects.filter(Q(verified=True) | Q(posted_by=request.user))
    else:
        referrals = Referral.objects.all()

    return render(request, "referrals/list.html", {
        "referrals": referrals.select_related("posted_by"),
        "can_post": request.user.role in (User.Role.ALUMNI, User.Role.ADMIN),
    })


@role_required("alumni", "admin")
def referral_post(request):
    if request.method == "POST":
        form = ReferralForm(request.POST, request.FILES)
        if form.is_valid():
            referral = form.save(commit=False)
            referral.posted_by = request.user
            # Admin-posted referrals are auto-verified; alumni-posted ones
            # go into the moderation queue.
            referral.verified = request.user.role == User.Role.ADMIN
            referral.save()
            messages.success(request, "Referral posted. It will appear to students once verified." if not referral.verified else "Referral posted.")
            return redirect("referrals:list")
    else:
        form = ReferralForm()
    return render(request, "referrals/post.html", {"form": form})
