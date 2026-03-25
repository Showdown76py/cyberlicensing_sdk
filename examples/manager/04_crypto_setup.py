"""
Cryptographic signing setup and key rotation workflow.

Ed25519 signing is enabled per project. When active:
  • Every /validate_license response is signed by the server.
  • The SDK (LicenseClient) verifies the signature before returning.
  • The HWID is encrypted with SealedBox — never sent in clear text.
  • anti-replay: timestamp + nonce added to every request.

Key rotation generates a new key pair. All SDK clients must be updated
with the new public key before the old requests stop being verified.
"""

import os
from authlix import ManagerClient, LicenseClient

BASE_URL   = "https://authlix.io"
USERNAME   = os.environ.get("CL_USERNAME",   "admin")
API_KEY    = os.environ.get("CL_API_KEY",    "sk_live_XXXXXXXXXXXXXXXX")
PROJECT_ID = int(os.environ.get("CL_PROJECT_ID", "42"))

manager = ManagerClient(base_url=BASE_URL)
manager.authenticate(USERNAME, api_key=API_KEY)

# --- 1. Enable crypto ---
result = manager.toggle_crypto(project_id=PROJECT_ID, enabled=True)
print(f"Crypto enabled: {result['crypto_enabled']}")
public_key = result.get("signing_public_key")
print(f"Public key    : {public_key}")

# --- 2. Retrieve the public key (no auth required — safe to call from clients) ---
pk_data = manager.get_public_key(project_id=PROJECT_ID)
assert pk_data["public_key"] == public_key
print("Public key confirmed via unauthenticated endpoint.")

# --- 3. Use the public key in LicenseClient ---
print("\n--- Validate with crypto ---")
client = LicenseClient(
    base_url=BASE_URL,
    project_id=PROJECT_ID,
    public_key=public_key,
)
# client.validate_with_environment("CL-XXXX-XXXX")  # uncomment with a real key

# --- 4. Rotate the signing key (e.g. if the key may have been compromised) ---
print("\n--- Key rotation ---")
rotate_result = manager.rotate_signing_key(project_id=PROJECT_ID)
new_public_key = rotate_result["signing_public_key"]
print(f"New public key: {new_public_key}")
print("→ Update all deployed LicenseClient instances with the new public key.")

# Clients using the old key should be updated:
client.public_key = new_public_key

# --- 5. Disable crypto (if you want to revert) ---
# manager.toggle_crypto(project_id=PROJECT_ID, enabled=False)
# print("Crypto disabled.")
