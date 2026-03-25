"""
Update client-editable metadata from the end-user side.

Only fields that the project manager marked as `client_editable: true`
in the metadata schema can be updated this way. Attempting to write a
non-editable field returns HTTP 403.

Typical use case: store the user's display name, locale setting or any
other preference the app should persist server-side alongside the license.
"""

from authlix import LicenseClient, ForbiddenError, BadRequestError, ApiError

BASE_URL = "https://authlix.io"
PROJECT_ID = 42
LICENSE_KEY = "CL-XXXX-XXXX-XXXX"

client = LicenseClient(base_url=BASE_URL, project_id=PROJECT_ID)

try:
    result = client.update_client_metadata(
        key=LICENSE_KEY,
        metadata={
            "notes": "Migrated to new workstation",
            "locale": "fr-FR",
        },
    )
    print("Metadata updated successfully.")
    print(result)

except ForbiddenError as exc:
    # Non-editable field or inactive license
    print(f"Permission denied: {exc}")

except BadRequestError as exc:
    print(f"Bad request: {exc}")

except ApiError as exc:
    print(f"API error {exc.status_code}: {exc}")
