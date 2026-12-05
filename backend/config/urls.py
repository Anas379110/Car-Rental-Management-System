from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path


def health(_request):
    return JsonResponse({"status": "ok", "service": "carrental-api"})


urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/v1/health/", health),
    path("api/v1/auth/", include("core.auth_urls")),
    path("api/v1/", include("fleet.urls")),
    path("api/v1/", include("customers.urls")),
    path("api/v1/", include("bookings.urls")),
    path("api/v1/", include("reports.urls")),
]
