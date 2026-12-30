import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from lifeboat import __version__
from lifeboat.cli import main
from lifeboat.config import RULES


class CliTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def run_cli(self, *args, code=1):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            try:
                actual = main([str(self.root), *args])
            except SystemExit as exc:
                actual = exc.code
        self.assertEqual(actual, code, err.getvalue())
        self.assertNotIn("Traceback", err.getvalue())
        if err.getvalue():
            self.assertEqual(code, 2)
            self.assertEqual(out.getvalue(), "")
            return err.getvalue()
        return out.getvalue()

    def test_terminal_and_version(self):
        self.assertIn(__version__, self.run_cli("--version", code=0))
        self.assertIn("7 missing", self.run_cli())
        self.assertIn("[human]", self.run_cli())

    def test_default_json_ignores_target_policy(self):
        (self.root / "lifeboat.toml").write_text('skip = ["license"]')
        results = json.loads(self.run_cli("--json"))
        self.assertIsInstance(results, list)
        self.assertEqual(sum(f["status"] == "missing" for f in results), 7)
        self.assertEqual(sum(f["status"] == "manual" for f in results), 3)
        self.assertTrue(
            all(
                set(f) == {"key", "title", "detail", "suggestion", "status", "evidence"}
                for f in results
            )
        )

    def test_markdown_is_an_actionable_checklist(self):
        output = self.run_cli("--markdown")
        self.assertIn("# Lifeboat continuity check", output)
        self.assertIn("- [ ]", output)
        self.assertIn("(manual)", output)

    def test_docs_and_absolute_paths_stay_private(self):
        (self.root / "README").write_text("sensitive-word\nmake test")
        for flag in ([], ["--json"], ["--markdown"]):
            output = self.run_cli(*flag)
            self.assertNotIn(str(self.root), output)
            self.assertNotIn("sensitive-word", output)
            self.assertIn("README:2", output)

    def test_clean_with_manual_and_skipped(self):
        (self.root / "README").write_text("Run pytest")
        args = [
            item
            for key in RULES
            if key not in ("readme", "test_guidance")
            for item in ("--skip", key)
        ]
        out = self.run_cli(*args, code=0)
        self.assertIn("5 skipped", out)
        self.assertIn("3 manual", out)

    def test_policy_and_flags_merge(self):
        cfg = self.root / "policy.toml"
        cfg.write_text('skip=["tests"]\nexclude=["README"]\nguides=["checks.txt"]')
        (self.root / "README").write_text("guide")
        (self.root / "checks.txt").write_text("cargo test")
        (self.root / "LICENSE").write_text("license")
        out = self.run_cli(
            "--config", str(cfg), "--exclude", "license", "--skip", "security"
        )
        self.assertIn("1 present", out)
        self.assertIn("2 skipped", out)
        self.assertIn("checks.txt:1", out)

    def test_bad_arguments(self):
        for args in (
            ["--markdown", "--json"],
            ["--skip", "handovr"],
            ["--config", "does-not-exist.toml"],
            ["--exclude", "../secret"],
            ["--exclude", "docs/*"],
        ):
            with self.subTest(args=args):
                self.assertIn("error:", self.run_cli(*args, code=2))

    def test_bad_toml_or_invalid_options(self):
        cfg = self.root / "policy.toml"
        for data in (
            "[",
            "ignore=[]",
            'skip="tests"',
            'skip=["bogus"]',
            "exclude=[1]",
            'guides=["/etc/hosts"]',
            'guides=["a/../b"]',
            "skip=" + json.dumps(RULES),
            "#" * 65537,
        ):
            with self.subTest(data=data[:20]):
                cfg.write_text(data)
                self.assertIn("error:", self.run_cli("--config", str(cfg), code=2))

    def test_incomplete_scan_still_exports_json(self):
        (self.root / "README").write_bytes(b"\0")
        results = json.loads(self.run_cli("--json", code=2))
        self.assertEqual(results[0]["status"], "unknown")

    def test_bad_root(self):
        self.root = self.root / "nonexistent"
        self.assertIn("directory", self.run_cli(code=2))

    def test_checked_in_reports_match_example(self):
        examples = Path(__file__).resolve().parents[1] / "examples"
        self.root = examples / "starter"
        for args, extension in (
            ([], "txt"),
            (["--json"], "json"),
            (["--markdown"], "md"),
        ):
            with self.subTest(extension=extension):
                expected = (examples / f"report.{extension}").read_text(
                    encoding="utf-8"
                )
                self.assertEqual(self.run_cli(*args), expected)
