from django.urls import path

from . import views

urlpatterns = [
    path("expenses/", views.expense_list, name="expense_list"),
    path("expenses/<int:pk>/edit/", views.expense_edit, name="expense_edit"),
]
