import base64
import hashlib
import hmac
import json

from app.payments.signature import verify_cryptomus_signature, verify_nowpayments_signature


def test_nowpayments_signature_ok() -> None:
    payload = {"payment_id": "1", "price_amount": 29, "price_currency": "usdttrc20"}
    body = json.dumps(payload, separators=(",", ":"), sort_keys=True)
    secret = "secret"
    sig = hmac.new(secret.encode(), body.encode(), hashlib.sha512).hexdigest()
    assert verify_nowpayments_signature(payload, sig, secret)


def test_cryptomus_signature_ok() -> None:
    payload = {"uuid": "u1", "amount": "29", "currency": "USDT"}
    raw = json.dumps(payload, separators=(",", ":")).encode()
    encoded = base64.b64encode(raw).decode()
    key = "k"
    sig = hashlib.md5(f"{encoded}{key}".encode()).hexdigest()
    assert verify_cryptomus_signature(raw, sig, key)
