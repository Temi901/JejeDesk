from decimal import Decimal

from django.db import transaction
from django.db.models import Max

from accounts.models import Business
from inventory.models import Product, StockMovement
from inventory.services import change_stock

from .models import Payment, Sale, SaleItem


class InvalidSale(Exception):
    pass


def _next_invoice_number(business):
    # Lock the business row so two simultaneous sales cannot take the same number.
    Business.objects.select_for_update().get(pk=business.pk)
    last = Sale.objects.filter(business=business).aggregate(m=Max("number"))["m"]
    return (last or 0) + 1


def create_sale(
    *,
    business,
    user,
    items,
    customer=None,
    amount_paid=Decimal("0"),
    method=Payment.Method.CASH,
    token=None,
):
    """Record a whole sale: sale, items, stock movements and payment, all or nothing.

    items is a list of (product_id, quantity) pairs. Prices always come from the database.
    """
    amount_paid = Decimal(amount_paid)
    with transaction.atomic():
        if token:
            existing = Sale.objects.filter(business=business, token=token).first()
            if existing:
                return existing  # same form submitted twice

        if customer is not None and customer.business_id != business.id:
            raise InvalidSale("Customer does not belong to this business.")

        wanted = {}
        for product_id, qty in items:
            if qty < 1:
                raise InvalidSale("Quantities must be at least 1.")
            wanted[product_id] = wanted.get(product_id, 0) + qty
        if not wanted:
            raise InvalidSale("Add at least one product.")

        # Lock every product in sorted order so concurrent sales cannot deadlock.
        products = {
            p.id: p
            for p in Product.objects.select_for_update()
            .filter(business=business, is_active=True, pk__in=list(wanted))
            .order_by("pk")
        }
        if len(products) != len(wanted):
            raise InvalidSale("One or more products are unavailable.")

        total = sum(
            (products[pid].selling_price * qty for pid, qty in wanted.items()),
            Decimal("0"),
        )
        if amount_paid < 0 or amount_paid > total:
            raise InvalidSale("Amount paid must be between zero and the total.")
        if amount_paid < total and customer is None:
            raise InvalidSale("Choose a customer for a sale that is not fully paid.")

        sale = Sale.objects.create(
            business=business,
            customer=customer,
            number=_next_invoice_number(business),
            token=token,
            total=total,
            amount_paid=amount_paid,
            created_by=user,
        )
        for pid in sorted(wanted):
            product, qty = products[pid], wanted[pid]
            SaleItem.objects.create(
                sale=sale,
                product=product,
                quantity=qty,
                unit_price=product.selling_price,  # snapshot
                unit_cost=product.cost_price,      # snapshot
            )
            change_stock(
                product_id=pid,
                business=business,
                change=-qty,
                reason=StockMovement.Reason.SALE,
                user=user,
                note=sale.invoice_code,
            )
        if amount_paid > 0:
            Payment.objects.create(
                business=business,
                sale=sale,
                amount=amount_paid,
                method=method,
                created_by=user,
            )
        return sale


def record_payment(*, sale_id, business, amount, method, user=None):
    """Record a later payment against a sale that still has a balance."""
    amount = Decimal(amount)
    with transaction.atomic():
        sale = Sale.objects.select_for_update().get(pk=sale_id, business=business)
        if amount <= 0:
            raise InvalidSale("Payment must be more than zero.")
        if amount > sale.balance:
            raise InvalidSale(f"Only {sale.balance} is still outstanding.")
        Payment.objects.create(
            business=business, sale=sale, amount=amount, method=method, created_by=user
        )
        sale.amount_paid += amount
        sale.save(update_fields=["amount_paid"])
        return sale
