import csv
from pathlib import Path
from ..models import Account


def load_accounts(path: Path, system: str) -> list[Account]:
    with path.open(newline="", encoding="utf-8-sig") as handle:
        result = []
        for row in csv.DictReader(handle):
            result.append(Account(
                system=system,
                username=(row.get("username") or "").strip(),
                email=(row.get("email") or "").strip().casefold(),
                account_status=(row.get("account_status") or "unknown").strip().casefold(),
                access_level=(row.get("access_level") or "unknown").strip().casefold(),
                owner_email=(row.get("owner_email") or "").strip().casefold(),
                source_id=(row.get("source_id") or "").strip(),
            ))
        return result
