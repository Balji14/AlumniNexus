from django.contrib import admin

from .models import Resource


@admin.register(Resource)
class ResourceAdmin(admin.ModelAdmin):
    list_display = ("book_name", "branch", "subject", "uploaded_by", "created_at")
    list_filter = ("branch",)
    search_fields = ("book_name", "subject", "branch")
