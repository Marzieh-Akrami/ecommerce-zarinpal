"""Session-backed shopping cart.

The cart lives in the session as {product_id: quantity}; it never touches the
database, so an anonymous visitor can build one before signing in. Totals are
always recomputed from current product prices, so a stale cart can never sell a
product at an old price.
"""
from .models import Product


class Cart:
    KEY = "cart"

    def __init__(self, request):
        self.session = request.session
        self.data = self.session.setdefault(self.KEY, {})

    def add(self, product_id, quantity=1):
        pid = str(product_id)
        self.data[pid] = self.data.get(pid, 0) + int(quantity)
        self.save()

    def set_quantity(self, product_id, quantity):
        pid = str(product_id)
        if int(quantity) <= 0:
            self.data.pop(pid, None)
        else:
            self.data[pid] = int(quantity)
        self.save()

    def remove(self, product_id):
        self.data.pop(str(product_id), None)
        self.save()

    def clear(self):
        self.session[self.KEY] = {}
        self.data = {}

    def save(self):
        self.session[self.KEY] = self.data
        self.session.modified = True

    def __len__(self):
        return sum(self.data.values())

    def __iter__(self):
        """Yield {product, quantity, subtotal} for products still in the catalogue."""
        products = Product.objects.filter(id__in=self.data.keys(), is_active=True)
        for product in products:
            qty = self.data[str(product.id)]
            yield {"product": product, "quantity": qty, "subtotal": product.price * qty}

    @property
    def total(self):
        return sum(line["subtotal"] for line in self)
