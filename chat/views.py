from django.core.exceptions import PermissionDenied
from django.db.models import Q
from django.shortcuts import get_object_or_404, render

from accounts.models import User
from accounts.permissions import role_required

from .models import Message, room_name_for


@role_required("student", "alumni")
def contact_list(request):
    # Students only ever see alumni, alumni only ever see students — admins
    # never appear here and never participate in chat.
    opposite_role = User.Role.ALUMNI if request.user.role == User.Role.STUDENT else User.Role.STUDENT
    contacts = User.objects.filter(role=opposite_role)
    return render(request, "chat/contacts.html", {"contacts": contacts})


@role_required("student", "alumni")
def chat_room(request, user_id):
    contact = get_object_or_404(User, pk=user_id)
    if contact.role == request.user.role or contact.role == User.Role.ADMIN:
        raise PermissionDenied("You can only chat with the opposite role.")

    history = Message.objects.filter(
        Q(sender=request.user, receiver=contact) | Q(sender=contact, receiver=request.user)
    ).select_related("sender", "receiver")

    return render(request, "chat/room.html", {
        "contact": contact,
        "room_name": room_name_for(request.user.id, contact.id),
        "history": history,
    })
