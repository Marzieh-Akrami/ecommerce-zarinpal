"""Order creation from a cart.

Kept separate from the views so the stock check, price snapshot and total
calculation are independently testable and reusable (e.g. from an admin action).
"""
from django.db import transaction

from .models import Order, OrderItem


class OutOfStockError(Exception):
    def __init__(self, product):
        super().__init__(f"Not enough stock for {product.name}")
        self.product = product


@transaction.atomic
def create_order_from_cart(user, cart):
    """Turn a cart into a PENDING order, decrementing stock atomically.

    Raises OutOfStockError (and rolls back) if any line exceeds available stock.
    """
    order = Order.objects.create(user=user, status=Order.Status.PENDING)
    for line in cart:
        product = line["product"]
        qty = line["quantity"]
        if qty > product.stock:
            raise OutOfStockError(product)
        OrderItem.objects.create(
            order=order,
            product=product,
            quantity=qty,
            unit_price=product.price,   # snapshot price at purchase time
        )
        product.stock -= qty
        product.save(update_fields=["stock"])
    order.recalculate_total()
    order.save(update_fields=["total"])
    return order
