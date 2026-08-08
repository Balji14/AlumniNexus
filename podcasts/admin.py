from django.contrib import admin

from .models import Podcast


@admin.register(Podcast)
class PodcastAdmin(admin.ModelAdmin):
    list_display = ("title", "alumni", "is_public", "created_at")
    list_filter = ("is_public",)
    search_fields = ("title", "alumni__name")
