from django.urls import path

from . import staff_views

urlpatterns = [
    path("staff/", staff_views.staff_list, name="staff_list"),
    path("staff/new/", staff_views.staff_add, name="staff_add"),
]
