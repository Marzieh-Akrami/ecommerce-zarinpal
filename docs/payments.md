# Payment integration (Zarinpal)

The checkout flow is a standard redirect-based gateway integration.

## Flow

```
buyer              storefront                 Zarinpal
  |  add to cart       |                         |
  |  checkout           |                         |
  |------------------->|  create PENDING order    |
  |                    |  request payment ------> |  (amount, callback_url)
  |                    | <------ authority ------|
  | <-- 302 StartPay --|                         |
  |-------------------------------------------  pay at gateway  --->|
  | <------------- 302 GET /payments/callback/<id>/?Authority=..&Status=OK
  |                    |  verify(amount, authority) --> |
  |                    | <--- code 100/101, ref_id -----
  | <-- result page ---|  order.status = PAID      |
```

## Endpoints used

- `POST /pg/v4/payment/request.json` -> `{ data: { authority, code } }`
- `POST /pg/v4/payment/verify.json` -> `{ data: { code, ref_id } }` where
  `code == 100` means verified now and `101` means already verified.
- Buyer is sent to `https://www.zarinpal.com/pg/StartPay/<authority>`.

## Correctness details

- **Amounts are integers** (Toman). No floating-point money.
- **Server-side verification only.** The `Status=OK` query parameter is a hint;
  the order is marked paid *only* after a successful `verify_payment` call, which
  is the authoritative confirmation.
- **Idempotent callback.** A repeated `OK` callback on an already-paid order does
  not change it -- important because gateway retries and user refreshes happen.
- **Sandbox mode.** `ZARINPAL["sandbox"] = True` (the default in development)
  short-circuits the network: it issues a `SANDBOX-...` authority and verifies it
  locally, so the entire flow is exercised in tests without hitting Zarinpal.

## Configuration

Set these environment variables for production:

```
DJANGO_DEBUG=0
DJANGO_SECRET_KEY=<long random string>
ZARINPAL_SANDBOX=0
ZARINPAL_MERCHANT_ID=<your 36-char merchant id>
SITE_BASE_URL=https://your-domain.example
```
