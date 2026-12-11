from django.contrib import admin

from .models import Expense


@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
    list_display = ("date", "category", "amount", "business", "created_by")
    list_filter = ("business", "category")

    def has_delete_permission(self, request, obj=None):
        return False
