import argparse
from datetime import datetime, timezone
from pathlib import Path
from .analysis import analyze_accounts
from .connectors.csv_source import load_accounts
from .connectors.aws_iam import collect_aws_iam_accounts
from .connectors.github_org import collect_github_members
from .evidence import generate_evidence
from .roster import load_roster

ROOT = Path(__file__).resolve().parents[2]


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate quarterly access review exceptions and sign-off evidence.")
    parser.add_argument("--aws", action="store_true", help="Collect read-only AWS IAM inventory")
    parser.add_argument("--github-org", help="Collect read-only GitHub organization members")
    parser.add_argument("--review-period", default=datetime.now(timezone.utc).strftime("%Y-Q") + str((datetime.now(timezone.utc).month - 1) // 3 + 1), help="Review period label, e.g. 2026-Q4")
    parser.add_argument("--output", type=Path, help="Output directory (default: reports/<UTC timestamp>)")
    args = parser.parse_args()

    roster = load_roster(ROOT / "data" / "hr_roster.csv")
    accounts = []
    for filename, system in [("aws_iam_users.csv", "aws_iam"), ("github_members.csv", "github")]:
        accounts.extend(load_accounts(ROOT / "data" / filename, system))
    if args.aws:
        accounts.extend(collect_aws_iam_accounts())
    if args.github_org:
        accounts.extend(collect_github_members(args.github_org))

    exceptions = analyze_accounts(accounts, roster)
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    output = args.output or ROOT / "reports" / run_id
    generate_evidence(accounts, exceptions, output, args.review_period)
    print(f"Review evidence generated: {output}")
    print(f"Accounts: {len(accounts)} | Exceptions: {len(exceptions)}")
    for item in exceptions:
        print(f"[{item.severity.upper()}] {item.system}/{item.username}: {item.exception_code}")
    return 0
