"""Zarinpal payment gateway client.

A thin, dependency-free wrapper over the Zarinpal REST API. A `sandbox` mode
short-circuits the network so the whole checkout flow is testable offline: it
issues a fake authority and, on verify, reports success for authorities that
follow the sandbox convention.
"""
from __future__ import annotations

import json
import urllib.error
import urllib.request

from django.conf import settings

SANDBOX_OK_PREFIX = "SANDBOX-"


class ZarinpalError(Exception):
    pass


class Zarinpal:
    def __init__(self, config=None):
        self.cfg = config or settings.ZARINPAL

    # ---- payment request ---------------------------------------------------
    def request_payment(self, *, amount, description, callback_url, mobile=None, email=None):
        """Ask the gateway for an authority token. Returns (authority, startpay_url)."""
        if self.cfg.get("sandbox"):
            authority = f"{SANDBOX_OK_PREFIX}{abs(hash((amount, description))) % 10**10:010d}"
            return authority, self.cfg["startpay_url"] + authority

        payload = {
            "merchant_id": self.cfg["merchant_id"],
            "amount": int(amount),
            "description": description,
            "callback_url": callback_url,
        }
        if mobile:
            payload["mobile"] = mobile
        if email:
            payload["email"] = email

        data = self._post(self.cfg["request_url"], payload)
        if data.get("data", {}).get("code") != 100:
            raise ZarinpalError(f"request failed: {data}")
        authority = data["data"]["authority"]
        return authority, self.cfg["startpay_url"] + authority

    # ---- verification ------------------------------------------------------
    def verify_payment(self, *, amount, authority):
        """Verify a payment. Returns (ok, ref_id_or_message)."""
        if self.cfg.get("sandbox"):
            if str(authority).startswith(SANDBOX_OK_PREFIX):
                return True, f"REF-{authority[-10:]}"
            return False, "sandbox: payment not completed"

        payload = {
            "merchant_id": self.cfg["merchant_id"],
            "amount": int(amount),
            "authority": authority,
        }
        data = self._post(self.cfg["verify_url"], payload)
        code = data.get("data", {}).get("code")
        if code in (100, 101):  # 100 = verified now, 101 = already verified
            return True, str(data["data"].get("ref_id", ""))
        return False, str(data.get("errors", data))

    # ---- transport ---------------------------------------------------------
    @staticmethod
    def _post(url, payload):
        body = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.URLError as e:
            raise ZarinpalError(f"network error: {e}") from e
