from django.urls import path

from . import views

app_name = "podcasts"

urlpatterns = [
    path("", views.podcast_list, name="list"),
    path("mine/", views.podcast_mine, name="mine"),
    path("upload/", views.podcast_upload, name="upload"),
    path("<int:pk>/delete/", views.podcast_delete, name="delete"),
]
