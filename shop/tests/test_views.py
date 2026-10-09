from django.test import TestCase
from django.urls import reverse

from shop.models import Order
from shop.tests.factories import make_product, make_user


class StorefrontViewTests(TestCase):
    def setUp(self):
        self.product = make_product("Delta", 2000, stock=5)

    def test_product_list_shows_active_products(self):
        hidden = make_product("Zeta", 1000, stock=1, category=self.product.category)
        hidden.is_active = False
        hidden.save()
        resp = self.client.get(reverse("shop:product_list"))
        assert resp.status_code == 200
        assert b"Delta" in resp.content
        assert b"Zeta" not in resp.content

    def test_add_to_cart_then_view_cart(self):
        resp = self.client.post(reverse("shop:cart_add", args=[self.product.id]), {"quantity": 2})
        assert resp.status_code == 302
        cart = self.client.get(reverse("shop:cart"))
        assert b"Delta" in cart.content
        assert b"4000" in cart.content  # 2 * 2000

    def test_update_and_remove_cart_lines(self):
        self.client.post(reverse("shop:cart_add", args=[self.product.id]), {"quantity": 2})
        self.client.post(reverse("shop:cart_update", args=[self.product.id]), {"quantity": 5})
        assert b"10000" in self.client.get(reverse("shop:cart")).content
        self.client.get(reverse("shop:cart_remove", args=[self.product.id]))
        assert b"empty" in self.client.get(reverse("shop:cart")).content.lower()


class CheckoutFlowTests(TestCase):
    def setUp(self):
        self.user = make_user()
        self.product = make_product("Epsilon", 3000, stock=4)

    def test_checkout_requires_login(self):
        resp = self.client.get(reverse("shop:checkout"))
        assert resp.status_code == 302
        assert "/admin/login/" in resp.url or "login" in resp.url

    def test_full_checkout_then_payment_callback_marks_paid(self):
        self.client.force_login(self.user)
        self.client.post(reverse("shop:cart_add", args=[self.product.id]), {"quantity": 2})

        # checkout -> redirects to the payment start view
        start = self.client.get(reverse("shop:checkout"))
        assert start.status_code == 302
        assert "/payments/start/" in start.url

        order = Order.objects.get(user=self.user)
        assert order.status == Order.Status.PENDING
        assert order.total == 6000

        # payment start -> redirects to the gateway (sandbox) StartPay URL
        gateway_redirect = self.client.get(reverse("payments:start", args=[order.id]))
        assert gateway_redirect.status_code == 302
        assert "StartPay" in gateway_redirect.url

        order.refresh_from_db()
        assert order.authority

        # simulate the gateway redirect back with Status=OK
        callback = self.client.get(
            reverse("payments:callback", args=[order.id]),
            {"Authority": order.authority, "Status": "OK"},
        )
        assert callback.status_code == 302
        order.refresh_from_db()
        assert order.status == Order.Status.PAID
        assert order.ref_id.startswith("REF-")

    def test_failed_payment_marks_order_failed(self):
        self.client.force_login(self.user)
        self.client.post(reverse("shop:cart_add", args=[self.product.id]), {"quantity": 1})
        self.client.get(reverse("shop:checkout"))
        order = Order.objects.get(user=self.user)
        self.client.get(reverse("payments:callback", args=[order.id]), {"Authority": order.authority, "Status": "NOK"})
        order.refresh_from_db()
        assert order.status == Order.Status.FAILED

    def test_callback_is_idempotent(self):
        self.client.force_login(self.user)
        self.client.post(reverse("shop:cart_add", args=[self.product.id]), {"quantity": 1})
        self.client.get(reverse("shop:checkout"))
        order = Order.objects.get(user=self.user)
        url = reverse("payments:callback", args=[order.id])
        self.client.get(url, {"Authority": order.authority, "Status": "OK"})
        first_ref = Order.objects.get(id=order.id).ref_id
        # a second OK callback must not change a paid order
        self.client.get(url, {"Authority": order.authority, "Status": "OK"})
        assert Order.objects.get(id=order.id).ref_id == first_ref
