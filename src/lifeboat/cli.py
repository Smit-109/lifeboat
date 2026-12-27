"""Command-line interface."""

import argparse
import json
from pathlib import Path

from lifeboat.checks import scan


def main() -> int:
    parser = argparse.ArgumentParser(prog="lifeboat", description="Check repository continuity basics locally.")
    parser.add_argument("path", nargs="?", default=".", help="repository directory (default: current directory)")
    parser.add_argument("--json", action="store_true", help="print machine-readable JSON")
    args = parser.parse_args()
    try:
        findings = scan(Path(args.path))
    except (OSError, NotADirectoryError) as exc:
        parser.error(str(exc))
    if args.json:
        print(json.dumps([finding.__dict__ for finding in findings], indent=2))
    else:
        print(f"Lifeboat continuity check: {Path(args.path).resolve()}\n")
        for item in findings:
            mark = {"present": "[ok]", "missing": "[todo]", "manual": "[human]"}[item.status]
            print(f"{mark} {item.title}\n    {item.detail}")
            if item.status != "present":
                print(f"    Next step: {item.suggestion}")
        missing = sum(item.status == "missing" for item in findings)
        print(f"\n{missing} documentation gap(s). Manual checks require a real handover drill.")
        print("This is a checklist aid, not a project health score or security audit.")
    return 1 if any(item.status == "missing" for item in findings) else 0


if __name__ == "__main__":
    raise SystemExit(main())
