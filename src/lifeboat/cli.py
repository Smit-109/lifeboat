"""Command-line interface. Reports go to stdout, diagnostics to stderr."""

import argparse
import json
from dataclasses import asdict
from pathlib import Path

from lifeboat import __version__
from lifeboat.checks import Finding, scan
from lifeboat.config import RULES, load_config


def report(findings: list[Finding], markdown: bool) -> str:
    marks = {
        "present": "ok",
        "missing": "todo",
        "manual": "human",
        "unknown": "unknown",
        "skipped": "skipped",
    }
    heading = "# " if markdown else ""
    counts = {status: sum(f.status == status for f in findings) for status in marks}
    lines = [
        heading + "Lifeboat continuity check",
        "",
        " | ".join(f"{n} {status}" for status, n in counts.items() if n),
        "Signals need human review. A clean scan cannot prove handover readiness.",
    ]
    for f in findings:
        prefix = (
            f"## {f.title} ({f.status})"
            if markdown
            else f"[{marks[f.status]}] {f.title}"
        )
        indent = "" if markdown else "    "
        lines.extend(["", prefix])
        if markdown:
            lines.append("")
        lines.append(indent + f.detail)
        if f.evidence:
            paths = ", ".join(f"`{p}`" if markdown else p for p in f.evidence)
            label = {"missing": "Searched", "unknown": "Skipped"}.get(
                f.status, "Evidence"
            )
            lines.append(indent + f"{label}: {paths}")
        if f.status not in {"present", "skipped"}:
            lines.append(
                indent + ("\n- [ ] " if markdown else "Next step: ") + f.suggestion
            )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="lifeboat",
        description="Check a local project for handover documentation.",
        epilog="Exit codes: 0 no gaps, 1 missing signals, 2 invalid input or incomplete scan.",
        allow_abbrev=False,
    )
    parser.add_argument(
        "path",
        nargs="?",
        default=".",
        type=Path,
        help="project directory (default: current directory)",
    )
    parser.add_argument(
        "--version", action="version", version=f"%(prog)s {__version__}"
    )
    output = parser.add_mutually_exclusive_group()
    output.add_argument("--json", action="store_true", help="print a JSON array")
    output.add_argument(
        "--markdown", action="store_true", help="print a Markdown handover checklist"
    )
    parser.add_argument("--config", type=Path, help="explicit trusted TOML policy file")
    parser.add_argument(
        "--skip",
        choices=RULES,
        metavar="RULE",
        action="append",
        default=[],
        help="disable a rule (repeatable): " + ", ".join(RULES),
    )
    parser.add_argument(
        "--exclude",
        action="append",
        default=[],
        metavar="PATH",
        help="ignore a relative file or directory (repeatable)",
    )
    args = parser.parse_args(argv)
    try:
        findings = scan(args.path, load_config(args.config, args.skip, args.exclude))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    if args.json:
        print(json.dumps([asdict(f) for f in findings], indent=2))
    else:
        print(report(findings, args.markdown))
    if any(f.status == "unknown" for f in findings):
        return 2
    return int(any(f.status == "missing" for f in findings))


if __name__ == "__main__":
    raise SystemExit(main())
