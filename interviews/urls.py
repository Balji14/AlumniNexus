from django.urls import path

from . import views

app_name = "interviews"

urlpatterns = [
    path("", views.interview_list, name="list"),
    path("create/", views.interview_create, name="create"),
    path("mine/", views.interview_mine, name="mine"),
    path("bookings/", views.interview_bookings, name="bookings"),
    path("<int:pk>/book/", views.interview_book, name="book"),
    path("<int:pk>/delete/", views.interview_delete, name="delete"),
]
