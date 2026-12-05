"""Storefront views: catalogue, product page, cart, checkout."""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .cart import Cart
from .models import Category, Product
from .orders import OutOfStockError, create_order_from_cart


def product_list(request):
    category_slug = request.GET.get("category")
    products = Product.objects.filter(is_active=True)
    if category_slug:
        products = products.filter(category__slug=category_slug)
    return render(request, "shop/product_list.html", {
        "products": products,
        "categories": Category.objects.all(),
        "active_category": category_slug,
    })


def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug, is_active=True)
    return render(request, "shop/product_detail.html", {"product": product})


def cart_add(request, product_id):
    if request.method != "POST":
        return redirect("shop:product_list")
    product = get_object_or_404(Product, id=product_id, is_active=True)
    Cart(request).add(product.id, request.POST.get("quantity", 1))
    messages.success(request, f"Added {product.name} to your cart.")
    return redirect("shop:cart")


def cart_detail(request):
    return render(request, "shop/cart.html", {"cart": Cart(request)})


def cart_update(request, product_id):
    if request.method != "POST":
        return redirect("shop:cart")
    Cart(request).set_quantity(product_id, request.POST.get("quantity", 0))
    return redirect("shop:cart")


def cart_remove(request, product_id):
    Cart(request).remove(product_id)
    return redirect("shop:cart")


@login_required
def checkout(request):
    """Create a PENDING order from the cart and hand off to the payment gateway."""
    cart = Cart(request)
    if len(cart) == 0:
        messages.info(request, "Your cart is empty.")
        return redirect("shop:product_list")

    try:
        order = create_order_from_cart(request.user, cart)
    except OutOfStockError as e:
        messages.error(request, str(e))
        return redirect("shop:cart")

    cart.clear()
    return redirect("payments:start", order_id=order.id)
