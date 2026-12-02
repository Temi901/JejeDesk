from django.urls import path

from . import views
from . import sale_views

urlpatterns = [
    path("customers/", views.customer_list, name="customer_list"),
    path("customers/new/", views.customer_create, name="customer_create"),
    path("sales/new/", sale_views.sale_new, name="sale_new"),
    path("sales/<int:pk>/", sale_views.sale_detail, name="sale_detail"),
    path("sales/", sale_views.sale_list, name="sale_list"),
    path("debts/", sale_views.debts, name="debts"),
    path("customer/<int:pk>/account/", sale_views.customer_account, name="customer_account"),
]
