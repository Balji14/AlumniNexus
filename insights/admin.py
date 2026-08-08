from django.contrib import admin

from .models import CompanyReview, InterviewExperience, SuccessStory


@admin.register(CompanyReview)
class CompanyReviewAdmin(admin.ModelAdmin):
    list_display = ("company", "rating", "posted_by", "verified", "created_at")
    list_filter = ("verified",)


@admin.register(SuccessStory)
class SuccessStoryAdmin(admin.ModelAdmin):
    list_display = ("title", "posted_by", "verified", "created_at")
    list_filter = ("verified",)


@admin.register(InterviewExperience)
class InterviewExperienceAdmin(admin.ModelAdmin):
    list_display = ("title", "company", "posted_by", "verified", "created_at")
    list_filter = ("verified",)
