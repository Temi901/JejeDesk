from datetime import date

from django.db.models import DecimalField, ExpressionWrapper, F, Sum
from django.shortcuts import render
from django.utils import timezone

from accounts.decorators import owner_required
from expenses.models import Expense
from sales.models import SaleItem

MONEY = DecimalField(max_digits=16, decimal_places=2)
LINE_REVENUE = ExpressionWrapper(F("quantity") * F("unit_price"), output_field=MONEY)
LINE_COST = ExpressionWrapper(F("quantity") * F("unit_cost"), output_field=MONEY)


def _date(raw):
    try:
        return date.fromisoformat(raw or "")
    except ValueError:
        return None


@owner_required
def report(request):
    business = request.user.business
    today = timezone.localdate()

    # Default period: the 1st of this month up to today.
    start = _date(request.GET.get("from")) or today.replace(day=1)
    end = _date(request.GET.get("to")) or today
    if start > end:
        start, end = end, start

    items = SaleItem.objects.filter(
        sale__business=business,
        sale__created_at__date__gte=start,
        sale__created_at__date__lte=end,
    )
    totals = items.aggregate(
        revenue=Sum(LINE_REVENUE), cost=Sum(LINE_COST), units=Sum("quantity")
    )
    revenue = totals["revenue"] or 0
    cost = totals["cost"] or 0
    units = totals["units"] or 0

    expenses = (
        Expense.objects.filter(business=business, date__gte=start, date__lte=end)
        .aggregate(t=Sum("amount"))["t"]
        or 0
    )

    gross = revenue - cost
    net = gross - expenses

    rows = []
    top = (
        items.values("product__name")
        .annotate(qty=Sum("quantity"), revenue=Sum(LINE_REVENUE), cost=Sum(LINE_COST))
        .order_by("-revenue")[:10]
    )
    for r in top:
        rows.append(
            {
                "name": r["product__name"],
                "qty": r["qty"],
                "revenue": r["revenue"],
                "profit": r["revenue"] - r["cost"],
            }
        )

    return render(
        request,
        "reports/report.html",
        {
            "start": start.isoformat(),
            "end": end.isoformat(),
            "revenue": revenue,
            "cost": cost,
            "gross": gross,
            "expenses": expenses,
            "net": net,
            "units": units,
            "rows": rows,
        },
    )
