from __future__ import annotations

import base64
import hashlib
import hmac
import json


def _canonical_now_payload(payload: dict[str, object]) -> str:
    return json.dumps(payload, separators=(",", ":"), sort_keys=True)


def verify_nowpayments_signature(payload: dict[str, object], signature: str, ipn_secret: str) -> bool:
    digest = hmac.new(ipn_secret.encode(), _canonical_now_payload(payload).encode(), hashlib.sha512).hexdigest()
    return hmac.compare_digest(digest, signature)


def verify_cryptomus_signature(raw_body: bytes, signature: str, api_key: str) -> bool:
    body_without_sign = json.loads(raw_body.decode())
    body_without_sign.pop("sign", None)
    encoded = base64.b64encode(json.dumps(body_without_sign, separators=(",", ":")).encode()).decode()
    digest = hashlib.md5(f"{encoded}{api_key}".encode()).hexdigest()
    return hmac.compare_digest(digest, signature)
