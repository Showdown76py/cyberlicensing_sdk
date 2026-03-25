"""
Day-to-day license management: list, look up by key, revoke,
extend expiration, reset HWID, upgrade plan, and delete.
"""

import os
from authlix import ManagerClient, NotFoundError, ForbiddenError

BASE_URL   = "https://authlix.io"
USERNAME   = os.environ.get("CL_USERNAME", "admin")
API_KEY    = os.environ.get("CL_API_KEY",  "sk_live_XXXXXXXXXXXXXXXX")
PROJECT_ID = int(os.environ.get("CL_PROJECT_ID", "42"))

manager = ManagerClient(base_url=BASE_URL)
manager.authenticate(USERNAME, api_key=API_KEY)

# --- List all licenses ---
licenses = manager.list_licenses(PROJECT_ID)
print(f"{len(licenses)} license(s) in project {PROJECT_ID}:")
for lic in licenses:
    status = "active" if lic["is_active"] else "REVOKED"
    print(f"  [{status}] {lic['key']}  expires={lic.get('expires_at', 'Lifetime')}  plan={lic.get('metadata', {}).get('plan', '—')}")

if not licenses:
    raise SystemExit("No licenses to demonstrate with. Run 01_setup_project.py first.")

first = licenses[0]
license_id = first["id"]
license_key = first["key"]

# --- Look up a single license by key (efficient, no full-list fetch) ---
try:
    found = manager.get_license_by_key(project_id=PROJECT_ID, license_key=license_key)
    print(f"\nLookup by key: id={found['id']}  active={found['is_active']}")
except NotFoundError:
    print("Key not found.")

# --- Revoke a license ---
manager.update_license(
    license_id=license_id,
    is_active=False,
    metadata={"plan": "revoked", "notes": "Chargeback"},
)
print(f"\nLicense {license_key} revoked.")

# --- Re-activate and upgrade plan ---
manager.update_license(
    license_id=license_id,
    is_active=True,
    metadata={"plan": "enterprise", "notes": "Upgraded after dispute resolved"},
)
print(f"License {license_key} re-activated with enterprise plan.")

# --- Extend expiration by 30 days ---
try:
    updated = manager.extend_license(project_id=PROJECT_ID, license_id=license_id, days=30)
    print(f"Expiration extended. New expires_at: {updated.get('expires_at')}")
except Exception as exc:
    print(f"extend_license skipped (lifetime key?): {exc}")

# --- Reset HWID binding (allow the user to activate on a new machine) ---
manager.update_license(license_id=license_id, reset_hwid=True)
print(f"HWID reset for license {license_key}. User can re-activate on a new machine.")

# --- Hard-delete a license (irreversible) ---
# Uncomment to actually delete:
# manager.delete_license(license_id=license_id)
# print(f"License {license_key} permanently deleted.")
