"""Django settings for the storefront.

Deliberately minimal: SQLite, the session cart, and the two local apps. Secrets
are read from the environment with safe development defaults.
"""
from pathlib import Path
import os

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "dev-insecure-key-change-me")
DEBUG = os.environ.get("DJANGO_DEBUG", "1") == "1"
ALLOWED_HOSTS = ["*"]

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "shop",
    "payments",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "shop.context.cart_summary",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Tehran"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# ---- Payment gateway (Zarinpal) -------------------------------------------
# In development the gateway is stubbed so the checkout flow is fully testable
# without hitting the network. Set ZARINPAL_SANDBOX=0 and provide a merchant id
# for production.
ZARINPAL = {
    "merchant_id": os.environ.get("ZARINPAL_MERCHANT_ID", "00000000-0000-0000-0000-000000000000"),
    "sandbox": os.environ.get("ZARINPAL_SANDBOX", "1") == "1",
    "callback_base": os.environ.get("SITE_BASE_URL", "http://localhost:8000"),
    "startpay_url": "https://www.zarinpal.com/pg/StartPay/",
    "request_url": "https://api.zarinpal.com/pg/v4/payment/request.json",
    "verify_url": "https://api.zarinpal.com/pg/v4/payment/verify.json",
}
