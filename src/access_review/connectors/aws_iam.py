from ..models import Account


def _policy_names(client, user_name: str) -> list[str]:
    """Return direct and group-attached policy names for one IAM user."""
    names = []
    names.extend(
        policy.get("PolicyName", "")
        for policy in client.list_attached_user_policies(UserName=user_name).get("AttachedPolicies", [])
    )
    names.extend(client.list_user_policies(UserName=user_name).get("PolicyNames", []))

    groups = client.list_groups_for_user(UserName=user_name).get("Groups", [])
    for group in groups:
        group_name = group["GroupName"]
        names.extend(
            policy.get("PolicyName", "")
            for policy in client.list_attached_group_policies(GroupName=group_name).get("AttachedPolicies", [])
        )
        names.extend(client.list_group_policies(GroupName=group_name).get("PolicyNames", []))
    return names


def collect_aws_iam_accounts() -> list[Account]:
    """Collect IAM users and direct/group policy indicators; read-only."""
    try:
        import boto3
    except ImportError as exc:
        raise RuntimeError("Install the project dependencies to use the AWS connector") from exc

    client = boto3.client("iam")
    paginator = client.get_paginator("list_users")
    accounts = []
    for page in paginator.paginate():
        for user in page.get("Users", []):
            username = user["UserName"]
            policy_names = _policy_names(client, username)
            admin = any(
                "AdministratorAccess" in name or name.casefold() in {"admin", "administrator"}
                for name in policy_names
            )
            # IAM does not provide a dependable HR email or accountable owner for every user.
            # Leave them blank rather than guessing; reconcile through an approved identity mapping.
            accounts.append(Account(
                system="aws_iam",
                username=username,
                email="",
                account_status="active",
                access_level="admin" if admin else "standard",
                owner_email="",
                source_id=user.get("Arn", username),
                collection_source="aws_iam_api",
            ))
    return accounts
