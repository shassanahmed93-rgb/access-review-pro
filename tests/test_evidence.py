import tempfile
import unittest
from pathlib import Path
from access_review.evidence import generate_evidence
from access_review.models import Account


class EvidenceTests(unittest.TestCase):
    def test_generates_inventory_packet_and_manifest(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            generate_evidence([Account("github", "sample", "", "active", "member", "", "1")], [], output, "2026-Q4")
            self.assertTrue((output / "github_inventory.csv").exists())
            packet = (output / "github_signoff.md").read_text()
            self.assertIn("Reviewer name", packet)
            self.assertIn("[Pending]", packet)
            self.assertTrue((output / "evidence_manifest.json").exists())


if __name__ == "__main__":
    unittest.main()
