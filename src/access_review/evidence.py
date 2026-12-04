import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from .models import Account, ExceptionRecord


def write_csv(path: Path, rows: list[dict], fieldnames: list[str]) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def generate_evidence(accounts: list[Account], exceptions: list[ExceptionRecord], output: Path, review_period: str) -> None:
    output.mkdir(parents=True, exist_ok=True)
    systems = sorted({a.system for a in accounts} | {e.system for e in exceptions})
    exception_rows = [e.to_dict() for e in exceptions]
    exception_fields = ["system", "username", "email", "exception_code", "severity", "details", "recommended_action"]
    write_csv(output / "exceptions.csv", exception_rows, exception_fields)
    (output / "exceptions.json").write_text(json.dumps(exception_rows, indent=2), encoding="utf-8")

    evidence_files = ["exceptions.csv", "exceptions.json"]
    for system in systems:
        system_accounts = [a for a in accounts if a.system == system]
        system_exceptions = [e for e in exceptions if e.system == system]
        inventory_name = f"{system}_inventory.csv"
        inventory_fields = ["system", "username", "email", "account_status", "access_level", "owner_email", "source_id", "collection_source"]
        write_csv(output / inventory_name, [a.to_dict() for a in system_accounts], inventory_fields)
        evidence_files.append(inventory_name)
        packet = [
            f"# Quarterly User Access Review: {system}", "",
            f"- Review period: {review_period}",
            f"- Generated (UTC): {datetime.now(timezone.utc).isoformat()}",
            f"- System: {system}", f"- Population count: {len(system_accounts)}",
            f"- Exceptions identified: {len(system_exceptions)}", "",
            "## Reviewer instructions", "",
            "Validate population completeness against the system-native export. Investigate each exception, record a decision and rationale, and retain remediation evidence. Do not treat automated flags as a final control conclusion.", "",
            "## Exceptions", "",
        ]
        if system_exceptions:
            packet.extend(["| Username | Email | Code | Severity | Reviewer decision | Rationale / ticket |", "|---|---|---|---|---|---|"])
            for item in system_exceptions:
                packet.append(f"| {item.username} | {item.email or 'Not available'} | {item.exception_code} | {item.severity} | **[Pending]** | [Complete during review] |")
        else:
            packet.append("No automated exceptions were identified. Reviewer must still validate the complete population.")
        packet.extend(["", "## Reviewer sign-off", "", "- Reviewer name: ______________________________", "- Reviewer title: ______________________________", "- Review date (UTC): ___________________________", "- Overall result: [ ] Approved  [ ] Approved with exceptions  [ ] Rejected", "- Review notes: _______________________________", "- Independent approver (if required): __________", "- Approval date: ______________________________", "", "## Evidence references", "", f"- Inventory: `{inventory_name}`", "- Exceptions: `exceptions.csv`", "- Source collection: synthetic or read-only connector; verify source and completeness before relying on this packet.", ""])
        packet_name = f"{system}_signoff.md"
        (output / packet_name).write_text("\n".join(packet), encoding="utf-8")
        evidence_files.append(packet_name)

    manifest = {"generated_at_utc": datetime.now(timezone.utc).isoformat(), "review_period": review_period, "account_count": len(accounts), "exception_count": len(exceptions), "files": {name: hashlib.sha256((output / name).read_bytes()).hexdigest() for name in sorted(evidence_files)}}
    (output / "evidence_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
