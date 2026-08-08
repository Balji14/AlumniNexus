from django.contrib import admin

from .models import Interview


@admin.register(Interview)
class InterviewAdmin(admin.ModelAdmin):
    list_display = ("role_title", "company", "alumni", "date", "time", "status", "booked_by")
    list_filter = ("status", "mode")
    search_fields = ("role_title", "company", "alumni__name")
