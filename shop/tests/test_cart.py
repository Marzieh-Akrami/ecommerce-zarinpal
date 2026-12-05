from django.test import TestCase

from shop.cart import Cart
from shop.tests.factories import make_product, request_with_session


class CartTests(TestCase):
    def setUp(self):
        self.p1 = make_product("Alpha", 1000, stock=10)
        self.p2 = make_product("Beta", 2500, stock=10)

    def test_add_and_count(self):
        cart = Cart(request_with_session())
        cart.add(self.p1.id, 2)
        cart.add(self.p2.id, 1)
        assert len(cart) == 3

    def test_total_recomputed_from_current_prices(self):
        request = request_with_session()
        Cart(request).add(self.p1.id, 2)
        # Price changes after the item was added.
        self.p1.price = 1500
        self.p1.save()
        cart = Cart(request)
        assert cart.total == 3000  # 2 * 1500, not 2 * 1000

    def test_set_quantity_to_zero_removes(self):
        request = request_with_session()
        Cart(request).add(self.p1.id, 2)
        cart = Cart(request)
        cart.set_quantity(self.p1.id, 0)
        assert len(cart) == 0

    def test_remove_and_clear(self):
        request = request_with_session()
        cart = Cart(request)
        cart.add(self.p1.id, 1)
        cart.add(self.p2.id, 1)
        cart.remove(self.p1.id)
        assert len(cart) == 1
        cart.clear()
        assert len(cart) == 0

    def test_inactive_products_drop_out_of_iteration(self):
        request = request_with_session()
        cart = Cart(request)
        cart.add(self.p1.id, 1)
        self.p1.is_active = False
        self.p1.save()
        assert list(cart) == []
