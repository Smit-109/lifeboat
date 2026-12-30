import tempfile
import unittest
from pathlib import Path

from lifeboat.checks import scan


class ScanTests(unittest.TestCase):
    def test_empty_repository_reports_documentation_gaps_and_manual_checks(self):
        with tempfile.TemporaryDirectory() as temp:
            results = scan(Path(temp))
        by_key = {item.key: item for item in results}
        self.assertEqual(by_key["readme"].status, "missing")
        self.assertEqual(by_key["license"].status, "missing")
        self.assertEqual(by_key["handover_drill"].status, "manual")
        self.assertEqual(by_key["access_recovery"].status, "manual")

    def test_detects_basic_project_documents_and_test_guidance(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "tests").mkdir()
            (root / "README.md").write_text(
                "Run tests with python -m unittest. See RELEASE.md.", encoding="utf-8"
            )
            for name in ("CONTRIBUTING.md", "SECURITY.md", "LICENSE", "RELEASE.md"):
                (root / name).write_text("Project guidance", encoding="utf-8")
            results = {item.key: item for item in scan(root)}
        for key in (
            "readme",
            "contributing",
            "security",
            "license",
            "tests",
            "test_guidance",
            "release_guidance",
        ):
            self.assertEqual(results[key].status, "present", key)

    def test_finds_guidance_in_contributing_and_docs(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "README.md").write_text("Project overview", encoding="utf-8")
            (root / "docs/dev").mkdir(parents=True)
            (root / "docs/community").mkdir(parents=True)
            (root / "docs/dev/contributing.rst").write_text(
                "Run pytest to check changes.", encoding="utf-8"
            )
            (root / "docs/community/release-process.rst").write_text(
                "Release process", encoding="utf-8"
            )
            results = {item.key: item for item in scan(root)}
        self.assertEqual(results["test_guidance"].status, "present")
        self.assertEqual(results["release_guidance"].status, "present")

    def test_rejects_non_directory(self):
        with tempfile.TemporaryDirectory() as temp:
            file = Path(temp) / "file"
            file.touch()
            with self.assertRaises(NotADirectoryError):
                scan(file)


if __name__ == "__main__":
    unittest.main()
