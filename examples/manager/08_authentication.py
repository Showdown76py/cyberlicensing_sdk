"""
Authentication patterns: password login, API key login, pre-set JWT token.

Shows the three ways to authenticate ManagerClient and how to reuse
a token across sessions to avoid unnecessary login round-trips.
"""

import os
import json
from pathlib import Path
from authlix import ManagerClient, AuthenticationError

BASE_URL = "https://authlix.io"
TOKEN_CACHE = Path("/tmp/cl_token.json")

# -----------------------------------------------------------------------
# Pattern A: password login (interactive / dev use)
# -----------------------------------------------------------------------
def login_with_password():
    manager = ManagerClient(base_url=BASE_URL)
    try:
        manager.authenticate(
            os.environ.get("CL_USERNAME", "admin"),
            password=os.environ.get("CL_PASSWORD", "s3cr3t"),
        )
        print("A: Logged in with password.")
        return manager
    except AuthenticationError as exc:
        raise SystemExit(f"Login failed: {exc}")

# -----------------------------------------------------------------------
# Pattern B: API key login (CI/automation — no password needed)
# -----------------------------------------------------------------------
def login_with_api_key():
    manager = ManagerClient(base_url=BASE_URL)
    try:
        manager.authenticate(
            os.environ.get("CL_USERNAME", "admin"),
            api_key=os.environ.get("CL_API_KEY", "sk_live_XXXXXXXXXXXXXXXX"),
        )
        print("B: Logged in with API key.")
        return manager
    except AuthenticationError as exc:
        raise SystemExit(f"Login failed: {exc}")

# -----------------------------------------------------------------------
# Pattern C: pre-set JWT token (reuse across script runs to avoid login)
# -----------------------------------------------------------------------
def login_with_cached_token():
    if TOKEN_CACHE.exists():
        cached = json.loads(TOKEN_CACHE.read_text())
        manager = ManagerClient(base_url=BASE_URL, token=cached["token"])
        print(f"C: Reusing cached token (set {cached['set_at']}).")
        return manager

    # No cache → fall back to API key login and store the token
    manager = login_with_api_key()
    TOKEN_CACHE.write_text(json.dumps({
        "token": manager.token,
        "set_at": __import__("datetime").datetime.utcnow().isoformat(),
    }))
    print(f"C: Token cached to {TOKEN_CACHE}.")
    return manager

# -----------------------------------------------------------------------
# Demo: all three patterns produce a usable manager
# -----------------------------------------------------------------------
if __name__ == "__main__":
    # Pick one pattern — in production use B or C
    # manager = login_with_password()
    manager = login_with_api_key()
    # manager = login_with_cached_token()

    projects = manager.list_projects()
    print(f"Accessible projects: {[p['name'] for p in projects]}")
