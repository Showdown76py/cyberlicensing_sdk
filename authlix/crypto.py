"""Cryptographic helpers for secure license validation.

Uses Ed25519 for signature verification and Curve25519 (SealedBox) for
HWID encryption, both derived from the project's public key.
"""

from __future__ import annotations

import json
import base64
import os
import time
from typing import Dict

from nacl.signing import VerifyKey
from nacl.public import SealedBox
from nacl.exceptions import BadSignatureError


def encrypt_hwid(public_key_hex: str, hwid: str) -> str:
    """Encrypt HWID using project's Curve25519 public key (SealedBox).

    The Ed25519 verify key is converted to a Curve25519 public key
    for asymmetric encryption. Only the server (with the private key)
    can decrypt the result.
    """
    verify_key = VerifyKey(bytes.fromhex(public_key_hex))
    curve_public = verify_key.to_curve25519_public_key()
    sealed_box = SealedBox(curve_public)
    encrypted = sealed_box.encrypt(hwid.encode("utf-8"))
    return base64.b64encode(encrypted).decode("ascii")


def verify_response(public_key_hex: str, response: Dict) -> Dict:
    """Verify Ed25519 signature on server response.

    Returns the payload (without signature field) if verification succeeds.
    Raises ValueError if signature is missing or invalid.
    """
    signature_hex = response.get("signature")
    if not signature_hex:
        raise ValueError("Response has no signature")

    payload = {k: v for k, v in response.items() if k != "signature"}
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"))

    verify_key = VerifyKey(bytes.fromhex(public_key_hex))
    try:
        verify_key.verify(canonical.encode("utf-8"), bytes.fromhex(signature_hex))
    except BadSignatureError:
        raise ValueError("Response signature verification failed")
    return payload


def generate_nonce() -> str:
    """Generate a random 16-byte hex nonce for anti-replay protection."""
    return os.urandom(16).hex()


def current_timestamp() -> int:
    """Return current Unix timestamp (seconds)."""
    return int(time.time())
