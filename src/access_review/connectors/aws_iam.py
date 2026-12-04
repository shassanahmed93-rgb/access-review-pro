from ..models import Account


def collect_aws_iam_accounts() -> list[Account]:
    """Collect IAM users and attached/inline policy indicators; read-only."""
    try:
        import boto3
    except ImportError as exc:
        raise RuntimeError("Install requirements.txt to use the AWS connector") from exc

    client = boto3.client("iam")
    paginator = client.get_paginator("list_users")
    accounts = []
    for page in paginator.paginate():
        for user in page.get("Users", []):
            username = user["UserName"]
            attached = client.list_attached_user_policies(UserName=username).get("AttachedPolicies", [])
            inline = client.list_user_policies(UserName=username).get("PolicyNames", [])
            groups = client.list_groups_for_user(UserName=username).get("Groups", [])
            policy_names = [p.get("PolicyName", "") for p in attached] + inline
            admin = any("AdministratorAccess" in name or name.lower() in {"admin", "administrator"} for name in policy_names)
            # IAM does not provide a dependable HR email or accountable owner for every user.
            # Leave them blank instead of guessing; reconcile using a separately approved mapping in production.
            accounts.append(Account(
                system="aws_iam", username=username, email="",
                account_status="active", access_level="admin" if admin else ("group_member" if groups else "standard"),
                owner_email="", source_id=user.get("Arn", username), collection_source="aws_iam_api",
            ))
    return accounts
