"""
Comprehensive error handling for LicenseClient.

Shows how to catch every exception the SDK can raise and how to
extract useful information from each one for logging or user feedback.
"""

import sys
from authlix import (
    LicenseClient,
    SignatureVerificationError,
    BadRequestError,
    ForbiddenError,
    NotFoundError,
    ApiError,
    AuthlixError,
)

BASE_URL = "https://authlix.io"
PROJECT_ID = 42
LICENSE_KEY = "CL-XXXX-XXXX-XXXX"

client = LicenseClient(base_url=BASE_URL, project_id=PROJECT_ID)
client.fetch_public_key()  # activates signature verification if crypto is on

try:
    result = client.validate_with_environment(LICENSE_KEY)
    print(f"OK — valid until {result['expires_at']}")

except SignatureVerificationError as exc:
    # The server's Ed25519 signature on the response didn't verify.
    # This could mean the public key is stale (after a rotation)
    # or, in the worst case, a MITM/tampered response.
    print(f"[SECURITY] Signature verification failed: {exc}", file=sys.stderr)
    sys.exit(2)

except NotFoundError as exc:
    # The license key does not exist in this project.
    print(f"[404] License not found: {exc}")

except ForbiddenError as exc:
    # HWID doesn't match the bound machine, or the license is inactive.
    print(f"[403] Access denied: {exc}")
    if exc.payload:
        print(f"      Payload: {exc.payload}")

except BadRequestError as exc:
    # The request was malformed — usually a code bug, not a user issue.
    print(f"[400] Bad request: {exc}")
    print(f"      Payload: {exc.payload}")

except ApiError as exc:
    # Any other 4xx / 5xx response from the server.
    print(f"[{exc.status_code}] API error: {exc}")
    print(f"      Payload: {exc.payload}")

except AuthlixError as exc:
    # Safety net for unexpected SDK-level errors (e.g. AuthenticationError
    # if you were using ManagerClient, or a network issue wrapped by the SDK).
    print(f"SDK error: {exc}", file=sys.stderr)
    sys.exit(1)
