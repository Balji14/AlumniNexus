from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("django-admin/", admin.site.urls),
    path("", include("core.urls")),
    path("accounts/", include("accounts.urls")),
    path("resources/", include("resources.urls")),
    path("referrals/", include("referrals.urls")),
    path("chat/", include("chat.urls")),
    path("interviews/", include("interviews.urls")),
    path("podcasts/", include("podcasts.urls")),
    path("insights/", include("insights.urls")),
    path("management/", include("adminpanel.urls")),
]

if not settings.USE_S3:
    # Serve locally-stored media directly. Fine for a small app without a
    # CDN/S3 bucket in front of it; once USE_S3=True, uploads are served
    # straight from the bucket instead and this route isn't needed.
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

handler403 = "core.views.handler403"
handler404 = "core.views.handler404"
handler500 = "core.views.handler500"
