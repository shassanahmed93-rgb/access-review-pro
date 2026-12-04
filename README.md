# AccessReview Pro

Automated quarterly user access review evidence for SOX-oriented IT General Controls (ITGC).

> **Portfolio simulation, not a compliance certification.** The included dataset is fictional. Live connectors are read-only inventory collectors. The tool identifies exceptions for human review; it does not revoke access, approve access, or determine whether an organization is SOX-compliant.

## What this proves

**Target role:** Associate IT Auditor / Junior GRC Analyst / IT Risk Analyst.

**Requirement demonstrated:** Operating a repeatable user access review control: obtain system access listings, reconcile identities to an authoritative HR roster, identify exceptions, document reviewer decisions, and retain reproducible evidence.

## What it builds

- Synthetic HR roster and AWS IAM / GitHub access inventories.
- Reconciliation by normalized email address.
- Exception detection for terminated users with access, unauthorized admin-level access, and accounts without an owner.
- Per-system reviewer sign-off packets with review scope, evidence inventory, exceptions, and blank decision fields.
- CSV and JSON outputs plus SHA-256 hashes for evidence integrity.
- Read-only AWS IAM and GitHub organization inventory connectors.
- Unit tests using fictional data only.

## Quick start

Requires Python 3.10+.

```bash
python -m venv .venv
# macOS/Linux
source .venv/bin/activate
# Windows PowerShell
# .venv\\Scripts\\Activate.ps1

pip install -e .
python -m access_review
```

The default run uses only local fictional data and requires no cloud account or credentials. Results are written to `reports/<UTC-run-id>/`.

## Run with live, read-only inventory

### AWS IAM

Install the project with `pip install -e .`, then configure AWS credentials using your normal AWS profile or environment. Use a dedicated test account and least-privilege read-only permissions.

```bash
aws sts get-caller-identity
python -m access_review --aws
```

Required IAM read permissions: `iam:ListUsers`, `iam:ListGroupsForUser`, `iam:ListAttachedUserPolicies`, `iam:ListUserPolicies`, `iam:ListAttachedGroupPolicies`, and `iam:ListGroupPolicies`. The connector does not create, update, or delete identities or permissions.

### GitHub organization

Create a fine-grained or classic token with the minimum organization-membership read access needed for your organization. Set the token and run:

```bash
export GITHUB_TOKEN="YOUR_READ_ONLY_TOKEN"
python -m access_review --github-org YOUR_ORG
```

The connector uses the GitHub REST API to list organization members and their role where available. GitHub membership data may not include an authoritative HR email or application-level permission inventory; missing fields are surfaced rather than guessed.

### Combined run

```bash
python -m access_review --aws --github-org YOUR_ORG
```

Live connectors append collected inventories to the fictional baseline for demonstration. For a real engagement, replace the synthetic baseline with approved, complete exports from the in-scope systems and verify source completeness before relying on the result.

## Example exceptions

The sample data intentionally includes:
- A terminated employee whose AWS identity remains enabled.
- A standard employee with AWS AdministratorAccess.
- A GitHub account with no accountable owner.
- A contractor with an expired engagement date.

The tool flags these conditions; a reviewer must validate each exception, assess compensating controls, assign remediation, and record the outcome.

## Control design and SOX / ITGC mapping

| Control activity | Evidence produced | Control objective |
|---|---|---|
| Obtain complete user listings | Source inventory CSV + run metadata | Completeness and accuracy of population |
| Reconcile to HR roster | Reconciliation fields in inventory | Access tied to current workforce status |
| Identify terminated users | `TERMINATED_USER_ACTIVE` exception | Timely removal of access |
| Review privileged access | `UNAUTHORIZED_ADMIN` exception | Privileged access is authorized |
| Identify unowned accounts | `NO_ACCOUNT_OWNER` exception | Every account has accountability |
| Perform periodic review | Per-system sign-off packet | Periodic access recertification |
| Retain review evidence | CSV, JSON, Markdown, SHA-256 manifest | Auditability and evidence integrity |

This is a **quarterly access review control design** aligned to common ITGC access-management expectations relevant to financial reporting. SOX applicability, control wording, frequency, population, evidence retention, and testing approach must be determined by the organization's control framework, auditor, and risk assessment. A functioning script alone does not establish control operating effectiveness.

## Reviewer workflow

1. Confirm the review period, in-scope systems, source owners, and population completeness.
2. Validate that HR data is authoritative and dated as of the review cutoff.
3. Investigate each exception with the manager/system owner.
4. Record a decision, rationale, remediation ticket/reference, reviewer, and date in the sign-off packet.
5. Obtain independent reviewer approval where required by policy.
6. Preserve the original source exports, generated evidence, approvals, and remediation proof under the organization's retention policy.

Sign-off packets deliberately contain blank decision fields. **The program never fabricates reviewer approval.**

## Output structure

```text
reports/<UTC-run-id>/
├── exceptions.csv
├── exceptions.json
├── evidence_manifest.json
├── aws_iam_inventory.csv
├── aws_iam_signoff.md
├── github_inventory.csv
├── github_signoff.md
└── synthetic_directory_inventory.csv
```

A system with no records still receives an inventory and sign-off packet. The manifest hashes generated evidence files; it does not prove source authenticity or completeness.

## Production considerations

Before using a tool like this in a real control environment, I would:
- Integrate with an authoritative HRIS and document data ownership, cutoff timing, and termination effective dates.
- Establish source completeness checks, pagination monitoring, API error handling, and reconciliation of totals to native console exports.
- Add manager-to-employee relationships, application entitlements, service accounts, break-glass accounts, and segregation-of-duties rules.
- Separate preparer and reviewer roles; enforce authenticated approvals and immutable audit logging.
- Store evidence in access-controlled, retention-managed storage with encryption and legal hold where applicable.
- Add exception aging, remediation ownership, escalation, retesting, and closure evidence.
- Validate matching rules and false positives with control owners and auditors.
- Use secrets management, scoped tokens, dependency scanning, CI, monitoring, and change control.

## What I learned

An access review is not just a list of users. It depends on a trustworthy population, a reliable identity match, clear ownership, risk-based exception rules, and evidence that a human reviewer actually made and documented a decision. Automation can make the review repeatable and expose anomalies, but it cannot replace management judgment or independent review. Missing HR attributes and incomplete API scopes are control-evidence limitations, not details to silently fill in.

## Tests

```bash
python -m unittest discover -s tests -v
```

## Safety and data handling

- All committed sample records are fictional.
- Never commit credentials, access tokens, production exports, or personal data.
- Run live collection only against systems you own or are explicitly authorized to assess.
- AWS and GitHub connectors are read-only.
- Review generated files before sharing them publicly.

## Project status

Portfolio demonstration. Synthetic-data workflow is designed to run locally; live integrations require your own authorized credentials and must be validated against the target tenant.
