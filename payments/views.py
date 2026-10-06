"""Payment flow: start (request authority), callback (verify), and result page."""
from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_GET

from shop.models import Order

from .gateway import Zarinpal, ZarinpalError
from .models import Payment


@login_required
def start(request, order_id):
    """Create a gateway payment request and redirect the buyer to Zarinpal."""
    order = get_object_or_404(Order, id=order_id, user=request.user)
    if not order.is_payable:
        return redirect("payments:result", order_id=order.id)

    gateway = Zarinpal()
    callback = settings.ZARINPAL["callback_base"] + f"/payments/callback/{order.id}/"
    try:
        authority, startpay_url = gateway.request_payment(
            amount=order.total,
            description=f"Order #{order.id}",
            callback_url=callback,
        )
    except ZarinpalError as e:
        order.status = Order.Status.FAILED
        order.save(update_fields=["status"])
        return render(request, "payments/error.html", {"message": str(e)}, status=502)

    order.authority = authority
    order.save(update_fields=["authority"])
    Payment.objects.create(order=order, authority=authority, amount=order.total)
    return redirect(startpay_url)


@require_GET
def callback(request, order_id):
    """Zarinpal redirects here with ?Authority=...&Status=OK|NOK."""
    order = get_object_or_404(Order, id=order_id)
    authority = request.GET.get("Authority", "")
    status = request.GET.get("Status", "")

    if status != "OK":
        order.status = Order.Status.FAILED
        order.save(update_fields=["status"])
        return redirect("payments:result", order_id=order.id)

    gateway = Zarinpal()
    try:
        ok, detail = gateway.verify_payment(amount=order.total, authority=authority)
    except ZarinpalError:
        ok, detail = False, "verification error"

    if ok and not order.is_payable:
        # Already processed (idempotent callback).
        return redirect("payments:result", order_id=order.id)

    if ok:
        order.status = Order.Status.PAID
        order.ref_id = detail
        order.save(update_fields=["status", "ref_id"])
        Payment.objects.filter(order=order, authority=authority).update(
            status=Payment.Status.VERIFIED, ref_id=detail
        )
    else:
        order.status = Order.Status.FAILED
        order.save(update_fields=["status"])

    return redirect("payments:result", order_id=order.id)


@login_required
def result(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, "payments/result.html", {"order": order})
