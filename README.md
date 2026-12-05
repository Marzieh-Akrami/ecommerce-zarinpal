# E-Commerce Storefront with Zarinpal

A complete Django storefront: catalogue, session cart, order creation with
atomic stock reservation, and a **Zarinpal** payment integration (request →
redirect → verify → result) with server-side verification and an idempotent
callback. **19 tests** cover the cart, orders, gateway and the full
checkout-to-paid flow.

## Highlights

- **Session cart** (`shop/cart.py`): works for anonymous visitors; totals are
  always recomputed from *current* prices, so a stale cart can never sell at an
  old price.
- **Atomic orders** (`shop/orders.py`): `create_order_from_cart` decrements stock
  and snapshots unit prices inside a transaction — an insufficient-stock line
  rolls the whole order back.
- **Zarinpal gateway** (`payments/gateway.py`): a dependency-free client with a
  **sandbox mode** that makes the whole flow testable offline.
- **Safe payment flow**: the order is marked paid only after server-side
  verification, and a repeated callback cannot double-process an order.
- **Django admin** for products, orders and payments (inline order items).

## Quick start

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_shop          # demo catalogue + admin/admin123
python manage.py runserver
```

Then open <http://localhost:8000/>. Add items to the cart, check out, and the
sandbox gateway will confirm the payment automatically. Admin: `/admin/`.

```bash
python manage.py test               # 19 tests
```

## Architecture

```
config/                 Django project (settings, urls, wsgi/asgi)
shop/
  models.py             Category, Product, Order, OrderItem
  cart.py               session-backed cart
  orders.py             atomic cart -> order + stock reservation
  context.py            exposes the cart badge to templates
  views.py / urls.py    catalogue, cart, checkout
  management/commands/seed_shop.py
  tests/                cart, orders, views + full checkout flow
payments/
  gateway.py            Zarinpal client (sandbox + live)
  models.py             Payment attempts
  views.py / urls.py    start, callback, result
  tests/
templates/              storefront pages
docs/payments.md        payment flow + configuration
```

## Money handling

All prices are **integers in Toman**. There is no floating-point currency
anywhere, which removes a whole class of rounding bugs. `OrderItem.unit_price`
is a *snapshot* taken at purchase time, so later price changes never rewrite
historical orders.

## License

MIT © Seyed Ahmad Golbooee
