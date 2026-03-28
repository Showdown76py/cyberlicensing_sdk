"""
Quotas & usage limits: monitor activation and device counts per license.

Quota policies are defined at the project level and enforced automatically
during validation. This example shows how to read usage summaries.
"""

import os
from authlix import ManagerClient, LicenseClient, QuotaExceededError

BASE_URL   = "https://authlix.io"
USERNAME   = os.environ.get("CL_USERNAME", "admin")
API_KEY    = os.environ.get("CL_API_KEY",  "sk_live_XXXXXXXXXXXXXXXX")
PROJECT_ID = int(os.environ.get("CL_PROJECT_ID", "42"))
LICENSE_ID = int(os.environ.get("CL_LICENSE_ID", "123"))

manager = ManagerClient(base_url=BASE_URL)
manager.authenticate(USERNAME, api_key=API_KEY)

# --- Read usage summary for a license ---
usage = manager.get_usage_summary(license_id=LICENSE_ID)
print("Usage summary:")
print(f"  Activations: {usage.get('activation_count')}/{usage.get('max_activations', '∞')}")
print(f"  Devices:     {usage.get('device_count')}/{usage.get('max_devices', '∞')}")
print(f"  Status:      {usage.get('quota_status')}")

if usage.get("grace_until"):
    print(f"  Grace period: until {usage['grace_until']}")

# --- Client-side: quota info is included in validation responses ---
client = LicenseClient(base_url=BASE_URL, project_id=PROJECT_ID)

try:
    result = client.validate_with_environment("CL-XXXX-XXXX")
    quota_info = result.get("quota_info", {})
    print(f"\nValidation quota status: {quota_info.get('quota_status')}")
    print(f"  Remaining activations: {quota_info.get('remaining_activations')}")
except QuotaExceededError as exc:
    print(f"\nQuota exceeded: {exc}")
    print("The license has reached its activation or device limit.")
