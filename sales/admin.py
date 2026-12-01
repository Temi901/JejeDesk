from django.contrib import admin

from .models import Customer, Payment, Sale, SaleItem


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ("name", "phone", "business")
    list_filter = ("business",)
    search_fields = ("name", "phone")


class SaleItemInline(admin.TabularInline):
    model = SaleItem
    extra = 0
    can_delete = False
    readonly_fields = ("product", "quantity", "unit_price", "unit_cost")

    def has_add_permission(self, request, obj=None):
        return False


class PaymentInline(admin.TabularInline):
    model = Payment
    extra = 0
    can_delete = False
    readonly_fields = ("business", "amount", "method", "created_by", "created_at")

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(Sale)
class SaleAdmin(admin.ModelAdmin):
    list_display = ("invoice_code", "business", "customer", "total", "amount_paid", "created_at")
    list_filter = ("business",)
    readonly_fields = (
        "business", "customer", "number", "token", "total",
        "amount_paid", "created_by", "created_at",
    )
    inlines = [SaleItemInline, PaymentInline]

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
