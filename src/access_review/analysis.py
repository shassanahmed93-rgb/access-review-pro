from .models import Account, ExceptionRecord

ADMIN_LEVELS = {"admin", "administrator", "owner", "super_admin", "super-admin"}


def analyze_accounts(accounts: list[Account], roster: dict[str, dict[str, str]]) -> list[ExceptionRecord]:
    exceptions = []
    for account in accounts:
        employee = roster.get(account.email) if account.email else None
        if employee and employee.get("employment_status", "").casefold() == "terminated" and account.account_status == "active":
            exceptions.append(ExceptionRecord(account.system, account.username, account.email, "TERMINATED_USER_ACTIVE", "high", "HR roster marks this identity terminated while the system account is active.", "Validate termination and disable access through the approved access-removal process."))
        elif employee and employee.get("employment_status", "").casefold() == "contractor":
            end_date = employee.get("employment_end_date", "")
            if end_date and account.account_status == "active":
                exceptions.append(ExceptionRecord(account.system, account.username, account.email, "CONTRACTOR_END_DATE_REVIEW", "medium", f"Contractor record has an end date ({end_date}); confirm engagement remains authorized.", "Obtain sponsor confirmation or initiate access removal."))
        if account.access_level in ADMIN_LEVELS and not (employee and employee.get("expected_admin", "").casefold() == "true"):
            exceptions.append(ExceptionRecord(account.system, account.username, account.email, "UNAUTHORIZED_ADMIN", "high", "Account has an admin-equivalent role but HR roster does not authorize admin access.", "Obtain documented approval or remove excess privilege."))
        if not account.owner_email:
            exceptions.append(ExceptionRecord(account.system, account.username, account.email, "NO_ACCOUNT_OWNER", "medium", "No accountable owner is recorded for this account.", "Assign an accountable business or system owner and retain approval."))
        if not employee and account.email:
            exceptions.append(ExceptionRecord(account.system, account.username, account.email, "IDENTITY_NOT_IN_HR_ROSTER", "medium", "Account email was not matched to the supplied HR roster.", "Validate whether this is a service, contractor, or otherwise authorized identity."))
        if not account.email:
            exceptions.append(ExceptionRecord(account.system, account.username, account.email, "EMAIL_NOT_AVAILABLE", "low", "Connector did not provide an email address; identity could not be reconciled by email.", "Reconcile using an approved immutable identity mapping."))
    return exceptions
