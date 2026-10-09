from django.test import TestCase

from shop.cart import Cart
from shop.models import Order
from shop.orders import OutOfStockError, create_order_from_cart
from shop.tests.factories import make_product, make_user, request_with_session


class OrderCreationTests(TestCase):
    def setUp(self):
        self.user = make_user()
        self.product = make_product("Gamma", 1000, stock=5)

    def _cart(self, qty):
        request = request_with_session()
        cart = Cart(request)
        cart.add(self.product.id, qty)
        return cart

    def test_order_created_with_snapshot_price_and_total(self):
        order = create_order_from_cart(self.user, self._cart(3))
        assert order.status == Order.Status.PENDING
        assert order.total == 3000
        item = order.items.get()
        assert item.unit_price == 1000
        assert item.subtotal == 3000

    def test_stock_is_decremented(self):
        create_order_from_cart(self.user, self._cart(2))
        self.product.refresh_from_db()
        assert self.product.stock == 3

    def test_insufficient_stock_raises_and_rolls_back(self):
        with self.assertRaises(OutOfStockError):
            create_order_from_cart(self.user, self._cart(99))
        assert Order.objects.count() == 0
        self.product.refresh_from_db()
        assert self.product.stock == 5  # unchanged

    def test_price_snapshot_is_immune_to_later_price_changes(self):
        order = create_order_from_cart(self.user, self._cart(1))
        self.product.price = 9999
        self.product.save()
        order.refresh_from_db()
        assert order.items.get().unit_price == 1000
