from django.conf import settings
from django.db import models
from django.db.models import F, Q


class Customer(models.Model):
    business = models.ForeignKey(
        "accounts.Business", on_delete=models.CASCADE, related_name="customers"
    )
    name = models.CharField(max_length=150)
    phone = models.CharField(max_length=20, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]
        constraints = [
            models.UniqueConstraint(
                fields=["business", "phone"],
                condition=~Q(phone=""),
                name="unique_customer_phone_per_business",
            )
        ]

    def __str__(self):
        return self.name


class Sale(models.Model):
    business = models.ForeignKey(
        "accounts.Business", on_delete=models.CASCADE, related_name="sales"
    )
    customer = models.ForeignKey(
        Customer, on_delete=models.PROTECT, null=True, blank=True, related_name="sales"
    )
    number = models.PositiveIntegerField()
    token = models.UUIDField(null=True, blank=True)
    total = models.DecimalField(max_digits=12, decimal_places=2)
    amount_paid = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["business", "number"], name="unique_invoice_number_per_business"
            ),
            models.UniqueConstraint(
                fields=["business", "token"], name="unique_sale_token_per_business"
            ),
            models.CheckConstraint(
                condition=Q(total__gte=0), name="sale_total_not_negative"
            ),
            models.CheckConstraint(
                condition=Q(amount_paid__gte=0) & Q(amount_paid__lte=F("total")),
                name="sale_paid_between_zero_and_total",
            ),
            models.CheckConstraint(
                condition=Q(customer__isnull=False) | Q(amount_paid__gte=F("total")),
                name="sale_credit_needs_customer",
            ),
        ]

    def __str__(self):
        return self.invoice_code

    @property
    def invoice_code(self):
        return f"INV-{self.number:04d}"

    @property
    def balance(self):
        return self.total - self.amount_paid

    @property
    def status(self):
        if self.amount_paid >= self.total:
            return "paid"
        if self.amount_paid == 0:
            return "unpaid"
        return "partial"


class SaleItem(models.Model):
    sale = models.ForeignKey(Sale, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(
        "inventory.Product", on_delete=models.PROTECT, related_name="sale_items"
    )
    quantity = models.PositiveIntegerField()
    unit_price = models.DecimalField(max_digits=12, decimal_places=2)
    unit_cost = models.DecimalField(max_digits=12, decimal_places=2)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(quantity__gt=0), name="saleitem_quantity_positive"
            )
        ]

    @property
    def line_total(self):
        return self.quantity * self.unit_price


class Payment(models.Model):
    class Method(models.TextChoices):
        CASH = "cash", "Cash"
        TRANSFER = "transfer", "Bank transfer"
        POS = "pos", "POS"
        OTHER = "other", "Other"

    business = models.ForeignKey(
        "accounts.Business", on_delete=models.CASCADE, related_name="payments"
    )
    sale = models.ForeignKey(Sale, on_delete=models.PROTECT, related_name="payments")
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    method = models.CharField(max_length=20, choices=Method.choices)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.CheckConstraint(
                condition=Q(amount__gt=0), name="payment_amount_positive"
            )
        ]
