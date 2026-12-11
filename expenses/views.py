from datetime import date

from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Sum
from django.shortcuts import get_object_or_404, redirect, render

from accounts.decorators import owner_required

from .forms import ExpenseForm
from .models import Expense


def _date(raw):
    try:
        return date.fromisoformat(raw or "")
    except ValueError:
        return None


@login_required
def expense_list(request):
    user = request.user
    business = user.business
    is_owner = user.role == user.Role.OWNER

    if request.method == "POST":
        form = ExpenseForm(request.POST)
        if form.is_valid():
            expense = form.save(commit=False)
            expense.business = business
            expense.created_by = user
            expense.save()
            return redirect("expense_list")
    else:
        form = ExpenseForm()

    expenses = Expense.objects.filter(business=business)
    start = _date(request.GET.get("from"))
    end = _date(request.GET.get("to"))
    if start:
        expenses = expenses.filter(date__gte=start)
    if end:
        expenses = expenses.filter(date__lte=end)

    total = expenses.aggregate(t=Sum("amount"))["t"] or 0
    page = Paginator(expenses.select_related("created_by"), 25).get_page(
        request.GET.get("page")
    )
    params = request.GET.copy()
    params.pop("page", None)
    return render(
        request,
        "expenses/expense_list.html",
        {
            "form": form,
            "page": page,
            "total": total,
            "is_owner": is_owner,
            "start": start.isoformat() if start else "",
            "end": end.isoformat() if end else "",
            "qs": params.urlencode(),
        },
    )


@owner_required
def expense_edit(request, pk):
    expense = get_object_or_404(Expense, pk=pk, business=request.user.business)
    if request.method == "POST":
        form = ExpenseForm(request.POST, instance=expense)
        if form.is_valid():
            form.save()
            return redirect("expense_list")
    else:
        form = ExpenseForm(instance=expense)
    return render(request, "expenses/expense_edit.html", {"form": form})
