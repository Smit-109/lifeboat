"""Small, explainable repository checks. No network access or code execution."""

import re
from dataclasses import dataclass
from pathlib import Path

from lifeboat.config import Config
from lifeboat.inventory import Entry, inventory


@dataclass(frozen=True)
class Finding:
    key: str
    status: str
    title: str
    detail: str
    suggestion: str
    evidence: tuple[str, ...] = ()


# Match command-shaped text, not badges, package version strings or "test suite".
TEST = re.compile(
    r"(?<![\w./-])(?:python[\d.]*(?: -[IP])? -m (?:unittest|pytest)|"
    r"(?:npm|pnpm|yarn|bun)(?: run)? test|go test|cargo(?: \+nightly)? test|"
    r"make (?:test|check)|(?:\./)?(?:mvnw? (?:clean )?(?:test|verify)|gradlew? test)|dotnet test|rake test|"
    r"(?:bin/)?bats (?:--tap )?test|bundle exec rspec)(?=$|[\s`.,;:)])"
    r"|(?:^|[`$] ?|[Rr]un |via |using |with |uv run |poetry run )(?:pytest|tox|nox)(?=$|[\s`.,;:)])"
    r"|^\$ rake$",
)
RELEASE = re.compile(
    r"\b(?:(?:npm|cargo|gem|uv) publish|twine upload|goreleaser release|"
    r"(?:cut|create|prepare|publish|tag|make) (?:a |the )?(?:new )?(?:github )?release(?! notes)|"
    r"(?:push|create) (?:a |the )?(?:version|release) tag)\b",
    re.IGNORECASE,
)

# key, title, observable signal, action
CHECKS = (
    (
        "readme",
        "Project overview",
        "a nonblank root README",
        "Add a README with the purpose, prerequisites and a first working example.",
    ),
    (
        "contributing",
        "Contribution guide",
        "a CONTRIBUTING document in a supported location",
        "Check for shared guidelines first. Document setup, checks and how to submit a change.",
    ),
    (
        "security",
        "Security policy file",
        "a nonempty SECURITY file",
        "Look for an organization policy. Document and verify a private reporting route.",
    ),
    (
        "license",
        "License file",
        "a recognized nonempty root license file",
        "Confirm reuse terms with the rights holders and include the appropriate license.",
    ),
    (
        "tests",
        "Test layout",
        "a conventional test directory or root test filename",
        "Identify the test location. For a monorepo, scan each package separately.",
    ),
    (
        "test_guidance",
        "Test instructions",
        "a recognized test command in contributor documentation",
        "Document the exact local test command, prerequisites and expected result.",
    ),
    (
        "release_guidance",
        "Release handover",
        "a named release guide or release instruction",
        "Write a RELEASE.md covering versioning, permissions, publishing and rollback.",
    ),
)

MANUAL = (
    Finding(
        "onboarding",
        "manual",
        "First use",
        "File presence cannot establish that setup works.",
        "Have a newcomer follow the README in a clean environment and reproduce the first example.",
    ),
    Finding(
        "handover_drill",
        "manual",
        "Second-person handover drill",
        "Documentation cannot establish that a backup maintainer can take over.",
        "Ask a second person to run tests, triage an issue and rehearse a release without publishing. Record where they needed help.",
    ),
    Finding(
        "access_recovery",
        "manual",
        "Access and recovery",
        "Account ownership, private reporting channels and permissions are outside this scan.",
        "Privately verify backup owners, recovery and credential rotation. Keep secrets out of reports.",
    ),
)


def _signals(key: str, entries: list[Entry]) -> tuple[str, tuple[str, ...]]:
    roles = {
        "test_guidance": {"readme", "contributing", "guide"},
        "release_guidance": {"readme", "contributing", "guide", "release"},
    }.get(key, {key})
    relevant = [e for e in entries if e.role in roles]
    for entry in relevant:
        if entry.problem:
            continue
        if key in ("test_guidance", "release_guidance") and entry.role != "release":
            pattern = TEST if key == "test_guidance" else RELEASE
            for number, line in enumerate(entry.text.splitlines(), 1):
                if key == "test_guidance" and re.search(
                    r"-D(?:skipTests|maven\.test\.skip)(?:=true)?(?:[\s`]|$)", line
                ):
                    continue
                if pattern.search(" ".join(line.split())):
                    return "present", (f"{entry.path}:{number}",)
        else:
            return "present", (entry.path,)

    problems = [
        f"{e.path} ({e.problem})"
        for e in entries
        if e.problem
        and (
            e.role in roles
            or (e.role == "folder" and key not in {"readme", "tests", "license"})
        )
    ]
    if problems:
        return "unknown", tuple(problems)
    return "missing", tuple(e.path for e in relevant)


def scan(root: Path, config: Config | None = None) -> list[Finding]:
    """Inspect one project root. Every signal is scoped to the chosen policy."""
    config = config or Config()
    if not root.is_dir():
        raise NotADirectoryError("expected an existing, readable repository directory")
    entries = inventory(root, config)
    findings = []
    for key, title, signal, suggestion in CHECKS:
        if key in config.skip:
            findings.append(
                Finding(
                    key,
                    "skipped",
                    title,
                    "Disabled by caller policy.",
                    "Review applicability before sharing.",
                )
            )
            continue
        status, evidence = _signals(key, entries)
        if status == "unknown":
            detail = "Could not check for " + signal + "."
            suggestion = (
                "Review the skipped input and retry with readable regular files."
            )
        else:
            detail = (
                ("Found " if status == "present" else "Did not detect ") + signal + "."
            )
        if config.exclude or config.guides:
            detail += " Custom paths applied."
        findings.append(Finding(key, status, title, detail, suggestion, evidence))
    return findings + list(MANUAL)
