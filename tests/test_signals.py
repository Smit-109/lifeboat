import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from lifeboat.checks import scan
from lifeboat.config import RULES, Config
from lifeboat.inventory import LIMIT


class SignalTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def write(self, name, data="guide"):
        path = self.root / name
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_text(data, encoding="utf-8")
        return path

    def results(self, **kwargs):
        return {f.key: f for f in scan(self.root, Config(**kwargs))}

    def test_all_checks_have_explanations_and_actions(self):
        results = self.results()
        self.assertEqual(
            tuple(k for k, v in results.items() if v.status == "missing"), RULES
        )
        for item in results.values():
            self.assertTrue(item.detail and item.suggestion)

    def test_real_layouts(self):
        self.write("Readme.md")
        self.write("docs/dev/contributing.rst", "Topic\n\n  $ go test ./...")
        self.write(".github/security.md")
        self.write("LICENSE-APACHE")
        self.write("ReleaseProcess.md")
        self.write("parser_test.go")
        report = self.results()
        for key in RULES:
            self.assertEqual(report[key].status, "present", key)
        self.assertEqual(
            report["test_guidance"].evidence, ("docs/dev/contributing.rst:3",)
        )

    def test_command_examples(self):
        for command in (
            "python3 -m unittest",
            "python -I -m unittest discover -s tests",
            "python3 -P -m pytest",
            "mvn clean verify",
            "Run pytest",
            "$ nox",
            "tox -e py",
            "cargo +nightly test",
            "bin/bats --tap test",
            "make check",
            "`npm test`",
            "pnpm run test",
            "./gradlew test",
            "dotnet test",
            "bundle exec rspec",
        ):
            with self.subTest(command=command):
                self.write("TESTING.md", command)
                self.assertEqual(self.results()["test_guidance"].status, "present")

    def test_command_false_positives(self):
        for text in (
            "nontoxic",
            "requires pytest",
            "install tox",
            "test suite",
            "A Bats test file",
            "Running the Rake Test Suite",
            "https://example.com/pytest",
            "run tests",
        ):
            with self.subTest(text=text):
                self.write("README", text)
                self.assertEqual(self.results()["test_guidance"].status, "missing")

    def test_release_badges_and_notes_are_not_instructions(self):
        self.write(
            "README.md",
            "Supported version 3. See latest releases and release notes. Deploy anywhere.",
        )
        self.assertEqual(self.results()["release_guidance"].status, "missing")
        self.write("CONTRIBUTING.rdoc", "Steps\nCreate a release tag")
        self.assertEqual(
            self.results()["release_guidance"].evidence, ("CONTRIBUTING.rdoc:2",)
        )

    def test_empty_files_do_not_count(self):
        for name in ("README", "CONTRIBUTING", "SECURITY.md", "LICENSE", "RELEASE.md"):
            self.write(name, "")
        self.assertTrue(
            all(f.status == "missing" for f in scan(self.root) if f.key in RULES)
        )

    def test_extra_guides_and_excluded_subtree(self):
        self.write("docs/dev/CONTRIBUTING.md", "make test")
        self.write("team/howto.md", "cargo publish")
        result = self.results(exclude=("docs",), guides=("team/howto.md",))
        self.assertEqual(result["test_guidance"].status, "missing")
        self.assertEqual(result["contributing"].status, "missing")
        self.assertEqual(result["release_guidance"].evidence, ("team/howto.md:1",))

    def test_binary_and_over_limit_are_unknown(self):
        for data in (b"\0npm test", b"x" * LIMIT + b"\nnpm test"):
            (self.root / "README").write_bytes(data)
            self.assertEqual(self.results()["test_guidance"].status, "unknown")

    def test_corrupt_utf8_around_command(self):
        (self.root / "README").write_bytes(b"\xff\npytest\n")
        self.assertEqual(self.results()["test_guidance"].evidence, ("README:2",))

    def test_read_failure_is_reported_and_other_signals_survive(self):
        self.write("README")
        self.write("LICENSE")
        with patch("lifeboat.inventory.os.open", side_effect=PermissionError):
            result = self.results()
        self.assertEqual(result["readme"].status, "unknown")
        self.assertEqual(result["license"].status, "present")

    @unittest.skipUnless(hasattr(os, "mkfifo"), "requires POSIX FIFO")
    def test_special_file_is_not_opened(self):
        os.mkfifo(self.root / "README")
        with patch("lifeboat.inventory.os.open", side_effect=AssertionError):
            self.assertEqual(self.results()["readme"].status, "unknown")

    @unittest.skipIf(os.name == "nt", "symlinks may require privileges")
    def test_symlink_files_and_ancestor_directories(self):
        with tempfile.TemporaryDirectory() as temp:
            outside = Path(temp)
            (outside / "CONTRIBUTING.md").write_text("pytest", encoding="utf-8")
            (self.root / "docs").symlink_to(outside, target_is_directory=True)
            (self.root / "README").symlink_to(outside / "CONTRIBUTING.md")
            with patch("lifeboat.inventory.os.open", side_effect=AssertionError):
                result = self.results(guides=("docs/CONTRIBUTING.md",))
            for key in ("readme", "contributing", "test_guidance"):
                self.assertEqual(result[key].status, "unknown")

    def test_command_with_skipped_tests(self):
        self.write("README.md", "mvn clean verify -DskipTests")
        self.assertEqual(self.results()["test_guidance"].status, "missing")

    def test_missing_extra_guide_is_incomplete(self):
        result = self.results(guides=("other/test.md",))
        self.assertEqual(result["test_guidance"].status, "unknown")

    def test_policy_cannot_hide_an_explicit_guide(self):
        with self.assertRaises(ValueError):
            self.results(guides=("docs/setup.md",), exclude=("docs",))

    def test_nonstandard_nested_layout(self):
        self.write("module/src/test/Example.java")
        self.assertEqual(self.results()["tests"].status, "missing")
        results = {f.key: f for f in scan(self.root / "module")}
        self.assertEqual(results["tests"].status, "present")
