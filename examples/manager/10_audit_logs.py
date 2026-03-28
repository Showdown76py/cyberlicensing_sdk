"""
Audit logs: browse and export the append-only activity trail.

Every significant action (license CRUD, API key changes, webhook updates)
is recorded with actor, timestamp, IP, and details.
"""

import os
from authlix import ManagerClient

BASE_URL   = "https://authlix.io"
USERNAME   = os.environ.get("CL_USERNAME", "admin")
API_KEY    = os.environ.get("CL_API_KEY",  "sk_live_XXXXXXXXXXXXXXXX")
PROJECT_ID = int(os.environ.get("CL_PROJECT_ID", "42"))

manager = ManagerClient(base_url=BASE_URL)
manager.authenticate(USERNAME, api_key=API_KEY)

# --- Browse recent audit events ---
logs = manager.list_audit_logs(project_id=PROJECT_ID, page=1, per_page=20)
print(f"Audit log — page {logs.get('page')}/{logs.get('pages')}, total: {logs.get('total')}")
for entry in logs["items"]:
    print(f"  [{entry['timestamp']}] {entry['action']} by {entry['actor']} — {entry.get('details', '')}")

# --- Export full trail as CSV ---
csv_data = manager.export_audit_logs(project_id=PROJECT_ID, fmt="csv")
with open("audit_export.csv", "w") as f:
    f.write(csv_data)
print(f"\nCSV export saved to audit_export.csv ({len(csv_data)} bytes)")

# --- Export as JSON ---
json_data = manager.export_audit_logs(project_id=PROJECT_ID, fmt="json")
print(f"JSON export: {len(json_data)} bytes")
