import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from audit import scan_content


class SecretScannerTests(unittest.TestCase):
    def test_detects_aws_access_key_identifier(self):
        value = "AKIA" + ("A" * 16)
        self.assertIn((1, "AWS_ACCESS_KEY_ID"), scan_content(value))

    def test_detects_github_token(self):
        value = "ghp_" + ("A" * 36)
        self.assertIn((1, "GITHUB_TOKEN"), scan_content(value))

    def test_detects_fine_grained_github_token(self):
        value = "github_pat_" + ("A" * 40)
        self.assertIn((1, "GITHUB_FINE_GRAINED_TOKEN"), scan_content(value))

    def test_detects_private_key_header(self):
        value = "-----BEGIN " + "PRIVATE KEY-----"
        self.assertIn((1, "PEM_PRIVATE_KEY"), scan_content(value))

    def test_ignores_secret_placeholders(self):
        content = "API_KEY=${{ secrets.API_KEY }}\nTOKEN=replace-me"
        self.assertEqual([], scan_content(content))

    def test_reports_line_number_without_returning_secret(self):
        value = "first line\n" + "sk_live_" + ("A" * 32)
        findings = scan_content(value)
        self.assertIn((2, "STRIPE_LIVE_SECRET"), findings)
        self.assertNotIn(value.splitlines()[1], str(findings))


if __name__ == "__main__":
    unittest.main()
