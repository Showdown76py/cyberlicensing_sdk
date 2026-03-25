"""
Basic license validation — no HWID binding, no crypto.

Use this for a quick proof-of-concept or when you manage HWID
yourself at the application level.
"""

from authlix import LicenseClient, ApiError

BASE_URL = "https://authlix.io"
PROJECT_ID = 42
LICENSE_KEY = "CL-XXXX-XXXX-XXXX"

client = LicenseClient(base_url=BASE_URL, project_id=PROJECT_ID)

try:
    result = client.validate_license(LICENSE_KEY)
    if result.get("valid"):
        print("License is valid.")
        print(f"  Expires : {result.get('expires_at')}")
        print(f"  Metadata: {result.get('metadata')}")
    else:
        print("License is invalid.")
except ApiError as exc:
    print(f"API error {exc.status_code}: {exc}")
