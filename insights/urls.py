from django.urls import path

from . import views

app_name = "insights"

urlpatterns = [
    path("reviews/", views.review_list, name="review_list"),
    path("reviews/post/", views.review_post, name="review_post"),
    path("stories/", views.story_list, name="story_list"),
    path("stories/post/", views.story_post, name="story_post"),
    path("experiences/", views.experience_list, name="experience_list"),
    path("experiences/post/", views.experience_post, name="experience_post"),
]
