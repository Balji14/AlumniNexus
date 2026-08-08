from django.urls import path

from . import views

app_name = "adminpanel"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("analytics/", views.analytics, name="analytics"),
    path("users/", views.user_list, name="user_list"),
    path("users/<int:pk>/toggle-active/", views.user_toggle_active, name="user_toggle_active"),
    path("role-conversion/", views.role_conversion, name="role_conversion"),
    path("role-conversion/<int:pk>/change/", views.user_change_role, name="user_change_role"),
    path("content-moderation/", views.content_moderation, name="content_moderation"),
    path("referrals/<int:pk>/verify/", views.referral_verify, name="referral_verify"),
    path("referrals/<int:pk>/delete/", views.referral_delete, name="referral_delete"),
    path("resources/<int:pk>/delete/", views.resource_delete, name="resource_delete"),
    path("podcasts/<int:pk>/delete/", views.podcast_delete, name="podcast_delete"),
    path("reviews/<int:pk>/verify/", views.review_verify, name="review_verify"),
    path("reviews/<int:pk>/delete/", views.review_delete, name="review_delete"),
    path("stories/<int:pk>/verify/", views.story_verify, name="story_verify"),
    path("stories/<int:pk>/delete/", views.story_delete, name="story_delete"),
    path("experiences/<int:pk>/verify/", views.experience_verify, name="experience_verify"),
    path("experiences/<int:pk>/delete/", views.experience_delete, name="experience_delete"),
]
