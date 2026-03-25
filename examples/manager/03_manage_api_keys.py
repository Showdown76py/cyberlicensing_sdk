"""
API key lifecycle management: create scoped keys for CI runners,
support bots or third-party integrations without sharing credentials.

A project-scoped key can only access licenses within the allowed projects.
A key with allow_all_projects=True has full operator access (use sparingly).
"""

import os
from authlix import ManagerClient

BASE_URL   = "https://authlix.io"
USERNAME   = os.environ.get("CL_USERNAME", "admin")
API_KEY    = os.environ.get("CL_API_KEY",  "sk_live_XXXXXXXXXXXXXXXX")
PROJECT_ID = int(os.environ.get("CL_PROJECT_ID", "42"))

manager = ManagerClient(base_url=BASE_URL)
manager.authenticate(USERNAME, api_key=API_KEY)

# --- Operator-wide view ---
all_keys = manager.list_api_keys()
print(f"Existing API keys ({len(all_keys)}):")
for k in all_keys:
    print(f"  id={k['id']}  label={k['label']}  all_projects={k.get('allow_all_projects')}")

# --- Create a CI runner key scoped to one project ---
ci_key = manager.create_api_key(
    label="CI Runner",
    project_ids=[PROJECT_ID],
    allow_all_projects=False,
)
# The raw secret is only returned once — store it securely (e.g. GitHub secret)
print(f"\nCI key created: id={ci_key['id']}  label={ci_key['label']}")
print(f"  Secret (save now): {ci_key.get('key', '—')}")

# --- Expand its scope to an additional project ---
manager.update_api_key(
    api_key_id=ci_key["id"],
    project_ids=[PROJECT_ID, PROJECT_ID + 1],
)
print(f"CI key scope expanded to projects [{PROJECT_ID}, {PROJECT_ID + 1}].")

# --- Per-project view (useful for dashboard) ---
project_keys = manager.list_project_api_keys(project_id=PROJECT_ID)
print(f"\nKeys scoped to project {PROJECT_ID}: {len(project_keys)}")
for k in project_keys:
    print(f"  id={k['id']}  label={k['label']}")

# --- Revoke the key when the automation is retired ---
# manager.delete_api_key(api_key_id=ci_key["id"])
# print(f"Key {ci_key['id']} revoked.")
