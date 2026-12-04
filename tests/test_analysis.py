import unittest
from access_review.analysis import analyze_accounts
from access_review.models import Account


class AnalysisTests(unittest.TestCase):
    def setUp(self):
        self.roster = {
            "terminated@example.test": {"employment_status": "terminated", "expected_admin": "false"},
            "active@example.test": {"employment_status": "active", "expected_admin": "false"},
        }

    def test_flags_terminated_admin_and_ownerless(self):
        accounts = [
            Account("aws_iam", "former-user", "terminated@example.test", "active", "standard", "owner@example.test", "1"),
            Account("github", "unexpected-admin", "active@example.test", "active", "owner", "owner@example.test", "2"),
            Account("github", "orphan", "", "active", "member", "", "3"),
        ]
        codes = {item.exception_code for item in analyze_accounts(accounts, self.roster)}
        self.assertIn("TERMINATED_USER_ACTIVE", codes)
        self.assertIn("UNAUTHORIZED_ADMIN", codes)
        self.assertIn("EMAIL_NOT_AVAILABLE", codes)
        self.assertIn("NO_ACCOUNT_OWNER", codes)

    def test_unknown_identity_is_flagged(self):
        account = Account("aws_iam", "external", "unknown@example.test", "active", "standard", "owner@example.test", "4")
        codes = {item.exception_code for item in analyze_accounts([account], self.roster)}
        self.assertIn("IDENTITY_NOT_IN_HR_ROSTER", codes)


if __name__ == "__main__":
    unittest.main()
