"""Run from the source tree and again from the candidate source archive."""

import re
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class DistributionTests(unittest.TestCase):
    def test_documentation_targets_ship_with_source(self):
        names = (
            "README.md",
            "CONTRIBUTING.md",
            "SECURITY.md",
            "RELEASE.md",
            "ROADMAP.md",
        )
        documents = [ROOT / name for name in names] + list((ROOT / "docs").glob("*.md"))
        for doc in documents:
            for target in re.findall(r"\]\(([^)]+)\)", doc.read_text(encoding="utf-8")):
                if target.startswith(("https://", "http://", "#")):
                    continue
                with self.subTest(document=doc.name, target=target):
                    self.assertTrue((doc.parent / target.split("#")[0]).exists())

    def test_package_description_uses_portable_links(self):
        metadata = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
        readme = ROOT / metadata["project"]["readme"]
        for target in re.findall(r"\]\(([^)]+)\)", readme.read_text(encoding="utf-8")):
            with self.subTest(target=target):
                self.assertTrue(target.startswith(("https://", "#")))
