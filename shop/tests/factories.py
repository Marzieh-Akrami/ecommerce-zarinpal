"""Small helpers for building test data."""
from django.contrib.auth.models import User
from django.contrib.sessions.middleware import SessionMiddleware
from django.test import RequestFactory

from shop.models import Category, Product


def make_product(name="Widget", price=100000, stock=5, category=None):
    category = category or Category.objects.create(name=f"Cat-{name}", slug=f"cat-{name.lower()}")
    return Product.objects.create(
        category=category, name=name, slug=name.lower().replace(" ", "-"),
        description="", price=price, stock=stock,
    )


def make_user(username="buyer", password="secret1"):
    return User.objects.create_user(username=username, password=password)


def request_with_session():
    """A real request carrying a session, for exercising the session cart."""
    request = RequestFactory().get("/")
    SessionMiddleware(lambda r: None).process_request(request)
    request.session.save()
    return request
