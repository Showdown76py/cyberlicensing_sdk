"""
Offline token verification on the client side.

This example shows how a client application can verify an offline activation
token locally using only the project's Ed25519 public key — no network needed.
"""

from authlix import LicenseClient, OfflineTokenError

# These would typically come from your application's configuration
# (embedded at build time or loaded from a local config file).
PUBLIC_KEY_HEX = "<your-project-ed25519-public-key>"

# The offline token is provided by the operator (via USB, email, QR code, etc.)
OFFLINE_TOKEN = "<paste-offline-token-here>"


def verify_license_offline():
    """Verify the offline token and extract license claims."""
    try:
        payload = LicenseClient.verify_offline_token_locally(
            OFFLINE_TOKEN,
            PUBLIC_KEY_HEX,
        )
    except OfflineTokenError as exc:
        print(f"License verification failed: {exc}")
        return None

    print("License verified offline:")
    print(f"  License ID:   {payload['license_id']}")
    print(f"  Machine hash: {payload['machine_hash']}")
    print(f"  Valid until:   {payload['exp']}")
    return payload


if __name__ == "__main__":
    result = verify_license_offline()
    if result:
        print("\nApplication may proceed.")
    else:
        print("\nApplication should exit or enter trial mode.")
