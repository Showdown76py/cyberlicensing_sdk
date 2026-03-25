"""
Validate a license with full cryptographic security:

  1. Fetch the project's Ed25519 public key from the server (once).
  2. HWID is encrypted with SealedBox (Curve25519) before being sent —
     the server decrypts it, the wire never leaks the plaintext HWID.
  3. Every request includes a fresh timestamp + nonce for anti-replay.
  4. The server signs the response with Ed25519; the SDK verifies the
     signature automatically before returning the result.

This mode provides the strongest guarantees: response authenticity,
HWID privacy and replay attack resistance.
"""

from authlix import LicenseClient, SignatureVerificationError, ForbiddenError, ApiError

BASE_URL = "https://authlix.io"
PROJECT_ID = 42
LICENSE_KEY = "CL-XXXX-XXXX-XXXX"

# --- Option A: let the SDK fetch the public key at runtime ---
client = LicenseClient(base_url=BASE_URL, project_id=PROJECT_ID)
public_key = client.fetch_public_key()

if public_key is None:
    print("Crypto is not enabled for this project. Falling back to plain validation.")
    result = client.validate_with_environment(LICENSE_KEY)
else:
    print(f"Public key loaded: {public_key[:16]}...")
    try:
        result = client.validate_with_environment(LICENSE_KEY)
    except SignatureVerificationError as exc:
        # The response signature didn't match — could be a MITM or tampered response.
        raise SystemExit(f"SECURITY: signature verification failed — {exc}")
    except ForbiddenError as exc:
        raise SystemExit(f"Access denied: {exc}")
    except ApiError as exc:
        raise SystemExit(f"API error {exc.status_code}: {exc}")

print("License valid!")
print(f"  Expires  : {result['expires_at']}")
print(f"  Metadata : {result['metadata']}")
print(f"  Signature: {result.get('signature', 'n/a')[:32]}...")

# --- Option B: embed the public key at build time (no round-trip) ---
# Paste the hex public key from your project dashboard or from
# manager.get_public_key(project_id).["public_key"]
#
# secure_client = LicenseClient(
#     base_url=BASE_URL,
#     project_id=PROJECT_ID,
#     public_key="<your-hex-public-key>",
# )
# result = secure_client.validate_with_environment(LICENSE_KEY)
