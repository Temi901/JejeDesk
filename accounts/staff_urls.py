from django.urls import path

from . import staff_views

urlpatterns = [
    path("staff/", staff_views.staff_list, name="staff_list"),
    path("staff/new/", staff_views.staff_add, name="staff_add"),
    path("staff/<int:pk>/toggle/", staff_views.staff_toggle, name="staff_toggle"),
    path("staff/<int:pk>/password/", staff_views.staff_password, name="staff_password"),
]
