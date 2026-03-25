"""
Multi-project operator view: list all projects you own or manage,
inspect each project's details, schema and license count.

Useful for a back-office dashboard or a deploy script that needs
to discover project IDs dynamically.
"""

import os
from authlix import ManagerClient

BASE_URL = "https://authlix.io"
USERNAME = os.environ.get("CL_USERNAME", "admin")
API_KEY  = os.environ.get("CL_API_KEY",  "sk_live_XXXXXXXXXXXXXXXX")

manager = ManagerClient(base_url=BASE_URL)
manager.authenticate(USERNAME, api_key=API_KEY)

projects = manager.list_projects()
print(f"{len(projects)} project(s) accessible:\n")

for p in projects:
    licenses = manager.list_licenses(p["id"])
    active   = sum(1 for l in licenses if l.get("is_active"))
    revoked  = len(licenses) - active

    schema_fields = p.get("metadata_schema") or []
    editable = [f["name"] for f in schema_fields if f.get("client_editable")]
    readonly = [f["name"] for f in schema_fields if not f.get("client_editable")]

    print(f"  [{p['id']}] {p['name']}")
    print(f"      Managers   : {', '.join(p.get('managers', [])) or '—'}")
    print(f"      Crypto     : {'enabled' if p.get('crypto_enabled') else 'disabled'}")
    print(f"      Licenses   : {len(licenses)} total  ({active} active, {revoked} revoked)")
    print(f"      Schema     : editable={editable}  readonly={readonly}")
    print()
