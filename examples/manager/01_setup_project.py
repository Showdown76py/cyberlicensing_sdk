"""
Full project setup: create a project, define a metadata schema,
enable cryptographic signing, and issue the first batch of licenses.

Run this once when onboarding a new product.
"""

import os
from authlix import ManagerClient

BASE_URL = "https://authlix.io"
USERNAME  = os.environ.get("CL_USERNAME", "admin")
API_KEY   = os.environ.get("CL_API_KEY",  "sk_live_XXXXXXXXXXXXXXXX")

manager = ManagerClient(base_url=BASE_URL)
manager.authenticate(USERNAME, api_key=API_KEY)

# 1. Create the project
project = manager.create_project(
    name="My Awesome App",
    description="Desktop tooling for the community",
)
project_id = project["id"]
print(f"Project created: id={project_id}  name={project['name']}")

# 2. Define the metadata schema
#    - `plan`  : set by the manager, read-only for clients
#    - `notes` : clients can freely update (e.g. machine description)
manager.update_metadata_schema(
    project_id=project_id,
    fields=[
        {"name": "plan",  "type": "string", "client_editable": False},
        {"name": "notes", "type": "string", "client_editable": True},
    ],
)
print("Metadata schema configured.")

# 3. Enable Ed25519 signing
result = manager.toggle_crypto(project_id=project_id, enabled=True)
public_key = result.get("signing_public_key") or manager.get_public_key(project_id)["public_key"]
print(f"Crypto enabled. Public key: {public_key[:32]}...")
print("  → Distribute this key to your application bundle.")

# 4. Delegate operations to a teammate
manager.add_project_manager(project_id=project_id, username="support_team")
print("support_team added as project manager.")

# 5. Issue a few licenses
PLANS = [
    ("pro",        30),
    ("enterprise", 365),
    ("lifetime",   None),
]

for plan, days in PLANS:
    lic = manager.create_license(
        project_id=project_id,
        days_valid=days,
        metadata={"plan": plan, "notes": ""},
    )
    print(f"  License created: {lic['key']}  plan={plan}  expires={lic.get('expires_at', 'Lifetime')}")
