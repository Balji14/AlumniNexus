from django.contrib import admin

from .models import Referral


@admin.register(Referral)
class ReferralAdmin(admin.ModelAdmin):
    list_display = ("role_title", "company", "posted_by", "verified", "created_at")
    list_filter = ("verified", "job_type")
    search_fields = ("role_title", "company")
    actions = ["mark_verified"]

    @admin.action(description="Mark selected referrals as verified")
    def mark_verified(self, request, queryset):
        queryset.update(verified=True)
