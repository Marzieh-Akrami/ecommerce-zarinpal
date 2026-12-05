"""Seed the catalogue with demo products and an admin user.

    python manage.py seed_shop
"""
from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from shop.models import Category, Product

CATALOGUE = {
    "Electronics": [
        ("Wireless Mouse", 450000, 25, "Ergonomic 2.4GHz wireless mouse."),
        ("Mechanical Keyboard", 1850000, 12, "Tactile switches, RGB backlight."),
        ("USB-C Hub", 790000, 30, "7-in-1 hub with HDMI and card reader."),
    ],
    "Accessories": [
        ("Laptop Sleeve", 320000, 40, "Water-resistant 14-inch sleeve."),
        ("Cable Organiser", 95000, 60, "Magnetic desk cable clips."),
    ],
    "Books": [
        ("Clean Code", 520000, 15, "A handbook of agile software craftsmanship."),
        ("The Pragmatic Programmer", 610000, 10, "Your journey to mastery."),
    ],
}


class Command(BaseCommand):
    help = "Create demo categories, products and a superuser."

    def handle(self, *args, **options):
        for cat_name, items in CATALOGUE.items():
            slug = cat_name.lower().replace(" ", "-")
            category, _ = Category.objects.get_or_create(name=cat_name, defaults={"slug": slug})
            for name, price, stock, desc in items:
                Product.objects.update_or_create(
                    slug=name.lower().replace(" ", "-"),
                    defaults={
                        "category": category, "name": name,
                        "price": price, "stock": stock, "description": desc, "is_active": True,
                    },
                )

        if not User.objects.filter(username="admin").exists():
            User.objects.create_superuser("admin", "admin@example.com", "admin123")
            self.stdout.write(self.style.WARNING("created superuser admin / admin123"))

        self.stdout.write(self.style.SUCCESS(
            f"seeded {Product.objects.count()} products in {Category.objects.count()} categories"
        ))
