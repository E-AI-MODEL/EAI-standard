"""Unit tests for release metadata; never creates a real tag or release."""
import unittest
from publish_releases import release_status, release_create_command


class ReleaseMetadataTests(unittest.TestCase):
    def test_existing_candidates_remain_prereleases(self):
        for version in ("0.4.0-candidate", "0.5.0-candidate", "0.5.1-candidate"):
            with self.subTest(version=version):
                self.assertEqual(release_status(version), {
                    "tagName": "v" + version, "isPrerelease": True, "isDraft": False})
                self.assertIn("--prerelease", release_create_command(version, "E-AI-MODEL/EAI-standard", "notes"))

    def test_official_point_release_is_not_prerelease(self):
        self.assertEqual(release_status("0.6.0"), {
            "tagName": "v0.6.0", "isPrerelease": False, "isDraft": False})
        args = release_create_command("0.6.0", "E-AI-MODEL/EAI-standard", "notes")
        self.assertIn("--verify-tag", args)
        self.assertNotIn("--prerelease", args)
        self.assertNotIn("--draft", args)

    def test_invalid_version_rejected(self):
        for version in ("0.6", "main", "0.6.0/", ""):
            with self.subTest(version=version), self.assertRaises(ValueError):
                release_status(version)


if __name__ == "__main__":
    unittest.main()
