from django.test import SimpleTestCase, override_settings

from payments.gateway import SANDBOX_OK_PREFIX, Zarinpal

SANDBOX = {
    "merchant_id": "x", "sandbox": True,
    "startpay_url": "https://sandbox.example/StartPay/",
    "request_url": "", "verify_url": "", "callback_base": "http://testserver",
}


@override_settings()
class SandboxGatewayTests(SimpleTestCase):
    def gateway(self):
        return Zarinpal(SANDBOX)

    def test_request_payment_returns_sandbox_authority_and_url(self):
        authority, url = self.gateway().request_payment(
            amount=5000, description="Test", callback_url="http://testserver/cb"
        )
        assert authority.startswith(SANDBOX_OK_PREFIX)
        assert url == "https://sandbox.example/StartPay/" + authority

    def test_verify_succeeds_for_sandbox_authority(self):
        authority, _ = self.gateway().request_payment(
            amount=5000, description="Test", callback_url="http://testserver/cb"
        )
        ok, ref = self.gateway().verify_payment(amount=5000, authority=authority)
        assert ok is True
        assert ref.startswith("REF-")

    def test_verify_fails_for_unknown_authority(self):
        ok, msg = self.gateway().verify_payment(amount=5000, authority="nope")
        assert ok is False
