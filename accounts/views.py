from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db.models import F, Sum
from django.shortcuts import redirect, render
from django.utils import timezone

from expenses.models import Expense
from inventory.models import Product
from reports.views import LINE_COST, LINE_REVENUE
from sales.models import Sale, SaleItem

from .forms import SignupForm
from .verify import send_verification


def signup(request):
    if request.method == "POST":
        form = SignupForm(request.POST)
        if form.is_valid():
            user = form.save()
            send_verification(request, user)
            login(request, user)
            return redirect("dashboard")
    else:
        form = SignupForm()
    return render(request, "accounts/signup.html", {"form": form})


@login_required
def dashboard(request):
    ctx = {"revenue": 0, "expenses": 0, "profit": 0, "sales_count": 0, "low_stock": 0}
    business = request.user.business
    if business is not None:
        today = timezone.localdate()
        sales = Sale.objects.filter(business=business, created_at__date=today)
        items = SaleItem.objects.filter(
            sale__business=business, sale__created_at__date=today
        )
        totals = items.aggregate(revenue=Sum(LINE_REVENUE), cost=Sum(LINE_COST))
        revenue = totals["revenue"] or 0
        cost = totals["cost"] or 0
        expenses = (
            Expense.objects.filter(business=business, date=today)
            .aggregate(t=Sum("amount"))["t"]
            or 0
        )
        low_stock = Product.objects.filter(
            business=business,
            is_active=True,
            stock_quantity__lte=F("low_stock_level"),
        ).count()
        ctx = {
            "revenue": revenue,
            "expenses": expenses,
            "profit": revenue - cost - expenses,
            "sales_count": sales.count(),
            "low_stock": low_stock,
        }
    return render(request, "accounts/dashboard.html", ctx)

