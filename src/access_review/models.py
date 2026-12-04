from dataclasses import asdict, dataclass
from typing import Any


@dataclass(frozen=True)
class Account:
    system: str
    username: str
    email: str
    account_status: str
    access_level: str
    owner_email: str
    source_id: str
    collection_source: str = "synthetic"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ExceptionRecord:
    system: str
    username: str
    email: str
    exception_code: str
    severity: str
    details: str
    recommended_action: str

    def to_dict(self) -> dict[str, str]:
        return asdict(self)
