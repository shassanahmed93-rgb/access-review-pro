import csv
from pathlib import Path


def load_roster(path: Path) -> dict[str, dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as handle:
        rows = csv.DictReader(handle)
        roster = {}
        for row in rows:
            email = (row.get("email") or "").strip().casefold()
            if email:
                if email in roster:
                    raise ValueError(f"Duplicate HR email in roster: {email}")
                roster[email] = {key: (value or "").strip() for key, value in row.items()}
        return roster
