from django.conf import settings
from django.db import models
from django.db.models import Q
from django.utils import timezone


class Expense(models.Model):
    class Category(models.TextChoices):
        RENT = "rent", "Rent"
        TRANSPORT = "transport", "Transport"
        SALARY = "salary", "Salary"
        UTILITIES = "utilities", "Utilities"
        SUPPLIES = "supplies", "Supplies"
        MARKETING = "marketing", "Marketing"
        OTHER = "other", "Other"

    business = models.ForeignKey(
        "accounts.Business", on_delete=models.CASCADE, related_name="expenses"
    )
    category = models.CharField(max_length=20, choices=Category.choices)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    date = models.DateField(default=timezone.localdate)
    note = models.CharField(max_length=200, blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date", "-id"]
        constraints = [
            models.CheckConstraint(
                condition=Q(amount__gt=0), name="expense_amount_positive"
            )
        ]

    def __str__(self):
        return f"{self.get_category_display()} {self.amount}"
