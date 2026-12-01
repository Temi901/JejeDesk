import json
import uuid
from decimal import Decimal, InvalidOperation

from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from inventory.models import Product
from inventory.services import InsufficientStock

from .models import Customer, Payment, Sale
from .services import InvalidSale, create_sale, record_payment


def _parse_items(raw):
    """The cart arrives as JSON: [{"id": 3, "qty": 2}, ...]. Only ids and quantities, never prices."""
    try:
        return [(int(row["id"]), int(row["qty"])) for row in json.loads(raw or "[]")]
    except (ValueError, TypeError, KeyError):
        raise InvalidSale("The cart could not be read. Please try again.")


def _money(raw):
    try:
        value = Decimal((raw or "").strip() or "0")
        if not value.is_finite():
            raise InvalidOperation
        return value.quantize(Decimal("0.01"))
    except InvalidOperation:
        raise InvalidSale("That amount is not a valid number.")


def _method(raw):
    if raw not in Payment.Method.values:
        raise InvalidSale("Choose a valid payment method.")
    return raw


def _customer(raw, business):
    if not raw:
        return None
    try:
        pk = int(raw)
    except ValueError:
        raise InvalidSale("Choose a valid customer.")
    customer = Customer.objects.filter(pk=pk, business=business).first()
    if customer is None:
        raise InvalidSale("Choose a valid customer.")
    return customer


def _token(raw):
    try:
        return uuid.UUID(raw)
    except (ValueError, TypeError, AttributeError):
        raise InvalidSale("This form expired. Please try again.")


@login_required
def sale_new(request):
    user = request.user
    business = user.business
    error = None
    token = str(uuid.uuid4())
    cart_initial = []
    posted = {}

    if request.method == "POST":
        posted = request.POST
        token = request.POST.get("token", "")
        try:
            token_uuid = _token(token)
            items = _parse_items(request.POST.get("cart"))
            cart_initial = [{"id": i, "qty": q} for i, q in items]
            sale = create_sale(
                business=business,
                user=user,
                items=items,
                customer=_customer(request.POST.get("customer"), business),
                amount_paid=_money(request.POST.get("amount_paid")),
                method=_method(request.POST.get("method")),
                token=token_uuid,
            )
        except (InvalidSale, InsufficientStock) as exc:
            error = str(exc)
            try:
                uuid.UUID(token)
            except (ValueError, TypeError):
                token = str(uuid.uuid4())
        else:
            return redirect("sale_detail", pk=sale.id)

    products = [
        {
            "id": p.id,
            "name": p.name,
            "sku": p.sku or "",
            "price": str(p.selling_price),
            "stock": p.stock_quantity,
        }
        for p in Product.objects.filter(business=business, is_active=True).order_by("name")
    ]
    return render(
        request,
        "sales/sale_new.html",
        {
            "products": products,
            "cart_initial": cart_initial,
            "customers": Customer.objects.filter(business=business),
            "methods": Payment.Method.choices,
            "token": token,
            "error": error,
            "posted": posted,
        },
    )


@login_required
def sale_detail(request, pk):
    user = request.user
    sale = get_object_or_404(
        Sale.objects.select_related("customer", "created_by"),
        pk=pk,
        business=user.business,
    )
    error = None
    if request.method == "POST":
        try:
            record_payment(
                sale_id=sale.id,
                business=user.business,
                amount=_money(request.POST.get("amount")),
                method=_method(request.POST.get("method")),
                user=user,
            )
        except InvalidSale as exc:
            error = str(exc)
        else:
            return redirect("sale_detail", pk=sale.id)
    return render(
        request,
        "sales/sale_detail.html",
        {
            "sale": sale,
            "items": sale.items.select_related("product"),
            "payments": sale.payments.select_related("created_by"),
            "methods": Payment.Method.choices,
            "error": error,
        },
    )
