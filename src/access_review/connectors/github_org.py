import os
import requests
from ..models import Account


def collect_github_members(org: str) -> list[Account]:
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        raise RuntimeError("Set GITHUB_TOKEN to a read-only token with organization membership read access")
    headers = {"Accept": "application/vnd.github+json", "Authorization": f"Bearer {token}", "X-GitHub-Api-Version": "2022-11-28"}
    url = f"https://api.github.com/orgs/{org}/members"
    accounts = []
    while url:
        response = requests.get(url, headers=headers, params={"per_page": 100}, timeout=30)
        response.raise_for_status()
        for member in response.json():
            username = member["login"]
            role_response = requests.get(f"https://api.github.com/orgs/{org}/memberships/{username}", headers=headers, timeout=30)
            role_response.raise_for_status()
            role = role_response.json().get("role", "member")
            accounts.append(Account(
                system="github", username=username, email="", account_status="active",
                access_level="admin" if role == "admin" else "member", owner_email="",
                source_id=str(member.get("id", username)), collection_source="github_org_api",
            ))
        url = response.links.get("next", {}).get("url")
    return accounts
