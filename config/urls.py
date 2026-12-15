from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("accounts.urls")),
    path("", include("inventory.urls")),
    path("", include("sales.urls")),
    path("", include("expenses.urls")),
    path("", include("reports.urls")),
    path("", include("accounts.staff_urls")),
    path("", include("accounts.reset_urls")),
    path("", include("accounts.verify_urls")),
]
