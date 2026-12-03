"""The repo checks catch what they exist to catch."""

import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "checks"))

import check_links  # noqa: E402
import check_secrets  # noqa: E402


def flagged(line):
    return [label for label, p in check_secrets.PATTERNS if p.search(line)]


class SecretPatterns(unittest.TestCase):
    def test_catches_a_jwt(self):
        fake = "eyJ" + "a" * 20 + ".eyJ" + "b" * 20 + "." + "c" * 20
        self.assertTrue(flagged(f"KEY={fake}"))

    def test_catches_tokens(self):
        for fake in ["ghp_" + "x" * 36, "sbp_" + "1" * 40, "sk-ant-" + "z" * 30, "AKIA" + "A" * 16,
                     "-----BEGIN RSA PRIVATE KEY-----", "postgres://user:hunter2hunter2@db.example.com/x",
                     "SUPABASE_SERVICE_ROLE_KEY=" + "q" * 30]:
            self.assertTrue(flagged(fake), fake)

    def test_leaves_plain_text_alone(self):
        for ok in ["The export reads SUPABASE_URL and SUPABASE_ANON_KEY from the environment.",
                   "https://roadmates.co/roadmaps/data-scientist?utm_source=github",
                   "export SUPABASE_ANON_KEY=...   # never commit it"]:
            self.assertEqual(flagged(ok), [], ok)

    def test_env_files_are_forbidden(self):
        for name in [".env", "x/.env.local", "key.pem", "credentials.json"]:
            self.assertTrue(check_secrets.FORBIDDEN_FILES.search(name), name)
        self.assertIsNone(check_secrets.FORBIDDEN_FILES.search("README.md"))


class LinkPattern(unittest.TestCase):
    def test_extracts_the_road_slug(self):
        found = [m.group(1) for m in check_links.LINK.finditer(
            "see https://roadmates.co/roadmaps/data-scientist?utm_source=github and "
            "https://roadmates.co/roadmaps/ui-ux-designer/embed")]
        self.assertEqual(found, ["data-scientist", "ui-ux-designer"])


if __name__ == "__main__":
    unittest.main()
