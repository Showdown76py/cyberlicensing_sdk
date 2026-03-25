"""
Bulk license operations: generate a batch of keys at once, then
revoke a whole cohort (e.g. all licenses for a specific plan).

Useful for distribution campaigns, beta programs or mass revocations
after a fraud incident.
"""

import os
from authlix import ManagerClient

BASE_URL   = "https://authlix.io"
USERNAME   = os.environ.get("CL_USERNAME",   "admin")
API_KEY    = os.environ.get("CL_API_KEY",    "sk_live_XXXXXXXXXXXXXXXX")
PROJECT_ID = int(os.environ.get("CL_PROJECT_ID", "42"))

manager = ManagerClient(base_url=BASE_URL)
manager.authenticate(USERNAME, api_key=API_KEY)

# --- Bulk create 10 beta licenses (30 days, plan=beta) ---
BATCH_SIZE = 10
created = []

print(f"Creating {BATCH_SIZE} beta licenses...")
for i in range(BATCH_SIZE):
    lic = manager.create_license(
        project_id=PROJECT_ID,
        days_valid=30,
        metadata={"plan": "beta", "notes": f"beta-batch-{i+1}"},
    )
    created.append(lic)
    print(f"  {lic['key']}  expires={lic.get('expires_at')}")

print(f"\n{len(created)} licenses created.")

# --- Bulk revoke all licenses whose plan is 'beta' ---
# (e.g. after a beta program ends)
print("\nRevoking all beta licenses in the project...")
all_licenses = manager.list_licenses(PROJECT_ID)
revoked_count = 0

for lic in all_licenses:
    if lic.get("metadata", {}).get("plan") == "beta" and lic.get("is_active"):
        manager.update_license(
            license_id=lic["id"],
            is_active=False,
            metadata={"plan": "beta", "notes": "beta program ended"},
        )
        revoked_count += 1
        print(f"  Revoked {lic['key']}")

print(f"\n{revoked_count} beta license(s) revoked.")
