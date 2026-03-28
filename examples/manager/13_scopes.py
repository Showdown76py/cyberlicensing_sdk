"""
API Key Scopes: create API keys with granular permissions.

Scopes control what operations an API key can perform.
Legacy keys (pre-scopes) automatically have full access.
"""

import os
from authlix import ManagerClient, Scopes

BASE_URL   = "https://authlix.io"
USERNAME   = os.environ.get("CL_USERNAME", "admin")
API_KEY    = os.environ.get("CL_API_KEY",  "sk_live_XXXXXXXXXXXXXXXX")
PROJECT_ID = int(os.environ.get("CL_PROJECT_ID", "42"))

manager = ManagerClient(base_url=BASE_URL)
manager.authenticate(USERNAME, api_key=API_KEY)

# --- Available scopes ---
print("Available scopes:")
for scope in Scopes.ALL:
    print(f"  {scope}")

# --- Create a read-only key ---
read_only_key = manager.create_api_key(
    label="Dashboard Viewer",
    project_ids=[PROJECT_ID],
    scopes=[Scopes.LICENSES_READ, Scopes.PROJECTS_READ, Scopes.AUDIT_READ],
)
print(f"\nRead-only key created: {read_only_key['id']}")
print(f"  Secret (save now): {read_only_key.get('secret', '—')}")

# --- Create a CI key with write access ---
ci_key = manager.create_api_key(
    label="CI Pipeline",
    project_ids=[PROJECT_ID],
    scopes=[Scopes.LICENSES_READ, Scopes.LICENSES_WRITE],
)
print(f"\nCI key created: {ci_key['id']}")

# --- Create a webhook-only key ---
webhook_key = manager.create_api_key(
    label="Webhook Manager",
    project_ids=[PROJECT_ID],
    scopes=[Scopes.WEBHOOKS_MANAGE],
)
print(f"\nWebhook key created: {webhook_key['id']}")

# --- Create a full-access key (all scopes) ---
admin_key = manager.create_api_key(
    label="Admin Full Access",
    project_ids=[PROJECT_ID],
    scopes=Scopes.ALL,
)
print(f"\nFull-access key created: {admin_key['id']}")

# --- Clean up ---
# manager.delete_api_key(api_key_id=read_only_key["id"])
# manager.delete_api_key(api_key_id=ci_key["id"])
# manager.delete_api_key(api_key_id=webhook_key["id"])
# manager.delete_api_key(api_key_id=admin_key["id"])
