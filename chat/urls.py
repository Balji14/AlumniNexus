from django.urls import path

from . import views

app_name = "chat"

urlpatterns = [
    path("", views.contact_list, name="contacts"),
    path("with/<int:user_id>/", views.chat_room, name="room"),
]
