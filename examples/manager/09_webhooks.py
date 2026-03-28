"""
Webhook management: subscribe to license lifecycle events and receive
real-time HTTP callbacks on your own endpoints.

Events: license.created, license.activated, license.expired,
        license.revoked, quota.exceeded
"""

import os
from authlix import ManagerClient

BASE_URL   = "https://authlix.io"
USERNAME   = os.environ.get("CL_USERNAME", "admin")
API_KEY    = os.environ.get("CL_API_KEY",  "sk_live_XXXXXXXXXXXXXXXX")
PROJECT_ID = int(os.environ.get("CL_PROJECT_ID", "42"))

manager = ManagerClient(base_url=BASE_URL)
manager.authenticate(USERNAME, api_key=API_KEY)

# --- Register a webhook endpoint ---
webhook = manager.create_webhook(
    project_id=PROJECT_ID,
    url="https://my-app.io/hooks/authlix",
    events=["license.created", "license.revoked", "quota.exceeded"],
    secret="whsec_my_signing_secret",
)
print(f"Webhook created: id={webhook['id']}")

# --- List all webhooks for the project ---
webhooks = manager.list_webhooks(project_id=PROJECT_ID)
print(f"\nWebhooks for project {PROJECT_ID}: {len(webhooks)}")
for wh in webhooks:
    print(f"  #{wh['id']} → {wh['url']}  events={wh.get('events')}")

# --- Update events ---
manager.update_webhook(
    webhook_id=webhook["id"],
    events=["license.created", "license.activated"],
)
print(f"\nWebhook #{webhook['id']} events updated.")

# --- Send a test ping ---
test_result = manager.test_webhook(webhook_id=webhook["id"])
print(f"Test ping status: {test_result.get('status_code')}")

# --- View delivery history ---
deliveries = manager.list_webhook_deliveries(webhook_id=webhook["id"])
print(f"\nDelivery history ({len(deliveries)} entries):")
for d in deliveries:
    print(f"  {d['event_type']}  status={d.get('response_status')}  at={d.get('delivered_at')}")

# --- Clean up ---
# manager.delete_webhook(webhook_id=webhook["id"])
# print(f"Webhook #{webhook['id']} removed.")
