"""
Validate a license using the machine's environment.

validate_with_environment() automatically computes a stable HWID
(SHA-256 of MAC address + platform info) and includes it in the request.
The first time the key is validated on a machine, the HWID gets bound to it.
Subsequent validations from a different machine will fail with 403 HWID Mismatch.
"""

from authlix import LicenseClient, ForbiddenError, NotFoundError, ApiError

BASE_URL = "https://authlix.io"
PROJECT_ID = 42
LICENSE_KEY = "CL-XXXX-XXXX-XXXX"

client = LicenseClient(base_url=BASE_URL, project_id=PROJECT_ID)

try:
    result = client.validate_with_environment(LICENSE_KEY)
    print("License valid!")
    print(f"  Expires : {result['expires_at']}")
    print(f"  Metadata: {result['metadata']}")

except ForbiddenError as exc:
    # HWID mismatch or license inactive
    print(f"Access denied: {exc}")

except NotFoundError as exc:
    print(f"License not found: {exc}")

except ApiError as exc:
    print(f"Unexpected API error {exc.status_code}: {exc}")
