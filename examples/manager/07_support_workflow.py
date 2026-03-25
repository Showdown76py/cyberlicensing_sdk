"""
Support workflow: look up a customer's license by key, inspect its
current state, reset HWID if the user changed machine, extend if
near expiration, and add a support note.

This is the typical script a support agent would run from a CLI or
internal tool after receiving a support ticket.
"""

import os
import sys
from datetime import datetime, timezone, timedelta
from authlix import ManagerClient, NotFoundError, ForbiddenError

BASE_URL   = "https://authlix.io"
USERNAME   = os.environ.get("CL_USERNAME",   "admin")
API_KEY    = os.environ.get("CL_API_KEY",    "sk_live_XXXXXXXXXXXXXXXX")
PROJECT_ID = int(os.environ.get("CL_PROJECT_ID", "42"))

# Accept the license key as a CLI argument or fall back to an env var
LICENSE_KEY = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("CL_LICENSE_KEY", "CL-XXXX-XXXX-XXXX")

manager = ManagerClient(base_url=BASE_URL)
manager.authenticate(USERNAME, api_key=API_KEY)

# --- 1. Look up the license ---
try:
    lic = manager.get_license_by_key(project_id=PROJECT_ID, license_key=LICENSE_KEY)
except NotFoundError:
    raise SystemExit(f"Key {LICENSE_KEY} not found in project {PROJECT_ID}.")
except ForbiddenError:
    raise SystemExit("Insufficient permissions for this project.")

print(f"License: {lic['key']}")
print(f"  Active   : {lic['is_active']}")
print(f"  Expires  : {lic.get('expires_at', 'Lifetime')}")
print(f"  HWID     : {lic.get('metadata', {}).get('hwid', '(none)')}")
print(f"  Plan     : {lic.get('metadata', {}).get('plan', '—')}")
print(f"  Notes    : {lic.get('metadata', {}).get('notes', '—')}")
print(f"  Usage    : {lic.get('usage_data', {})}")

# --- 2. Re-activate if revoked ---
if not lic["is_active"]:
    ans = input("\nLicense is revoked. Re-activate? [y/N] ").strip().lower()
    if ans == "y":
        manager.update_license(license_id=lic["id"], is_active=True)
        print("Re-activated.")

# --- 3. Reset HWID (machine replacement) ---
hwid = lic.get("metadata", {}).get("hwid")
if hwid:
    ans = input(f"\nReset HWID ({hwid[:16]}...)? [y/N] ").strip().lower()
    if ans == "y":
        manager.update_license(license_id=lic["id"], reset_hwid=True)
        print("HWID reset. The user can now activate on a new machine.")

# --- 4. Extend expiration if near expiry ---
expires_at = lic.get("expires_at")
if expires_at and expires_at != "Lifetime":
    try:
        exp = datetime.fromisoformat(expires_at)
        days_left = (exp - datetime.now(timezone.utc)).days
        if days_left < 14:
            ans = input(f"\nExpires in {days_left} day(s). Extend by 30 days? [y/N] ").strip().lower()
            if ans == "y":
                updated = manager.extend_license(project_id=PROJECT_ID, license_id=lic["id"], days=30)
                print(f"Extended. New expiration: {updated.get('expires_at')}")
    except ValueError:
        pass

# --- 5. Add a support note ---
note = input("\nSupport note to attach (leave blank to skip): ").strip()
if note:
    manager.update_license(
        license_id=lic["id"],
        metadata={**lic.get("metadata", {}), "notes": note},
    )
    print("Note saved.")

print("\nDone.")
