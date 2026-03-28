"""
Offline activation: issue Ed25519-signed tokens that can be verified
on client machines without any network connectivity.

Workflow:
  1. Operator issues an offline token for a license + machine hash
  2. Token is transferred to the air-gapped machine (USB, email, etc.)
  3. Client verifies the token locally using the project's public key
  4. Operator can revoke tokens server-side at any time
"""

import os
from authlix import ManagerClient, LicenseClient, OfflineTokenError

BASE_URL   = "https://authlix.io"
USERNAME   = os.environ.get("CL_USERNAME", "admin")
API_KEY    = os.environ.get("CL_API_KEY",  "sk_live_XXXXXXXXXXXXXXXX")
LICENSE_ID = int(os.environ.get("CL_LICENSE_ID", "123"))
PROJECT_ID = int(os.environ.get("CL_PROJECT_ID", "42"))

manager = ManagerClient(base_url=BASE_URL)
manager.authenticate(USERNAME, api_key=API_KEY)

# --- Step 1: Issue an offline token (server-side) ---
result = manager.issue_offline_token(
    license_id=LICENSE_ID,
    machine_hash="sha256-of-machine-fingerprint",
    ttl_days=90,
)
offline_token = result["token"]
print(f"Offline token issued: id={result['id']}")
print(f"  Expires: {result['expires_at']}")
print(f"  Token:   {offline_token[:40]}...")

# --- Step 2: List all tokens for this license ---
tokens = manager.list_offline_tokens(license_id=LICENSE_ID)
print(f"\nOffline tokens for license #{LICENSE_ID}: {len(tokens)}")
for t in tokens:
    status = "revoked" if t.get("revoked") else "active"
    print(f"  #{t['id']}  machine={t['machine_hash']}  status={status}  expires={t['expires_at']}")

# --- Step 3: Verify on the client machine (no network) ---
# The public key would normally be embedded in the client application.
pub_key = manager.get_public_key(project_id=PROJECT_ID)
public_key_hex = pub_key["public_key"]

try:
    payload = LicenseClient.verify_offline_token_locally(
        offline_token,
        public_key_hex,
    )
    print(f"\nOffline verification OK:")
    print(f"  License ID:   {payload['license_id']}")
    print(f"  Machine hash: {payload['machine_hash']}")
    print(f"  Valid until:   {payload['exp']}")
except OfflineTokenError as exc:
    print(f"\nOffline token invalid: {exc}")

# --- Step 4: Revoke a token (server-side) ---
# manager.revoke_offline_token(token_id=result["id"])
# print(f"Token #{result['id']} revoked.")
