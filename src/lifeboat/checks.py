"""Small, explainable repository checks. No network access or code execution."""

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Finding:
    key: str
    status: str
    title: str
    detail: str
    suggestion: str


def _has_file(root: Path, *names: str) -> bool:
    return any((root / name).is_file() for name in names)


def scan(root: Path) -> list[Finding]:
    """Inspect repository metadata and docs without executing repository content."""
    root = root.resolve()
    if not root.is_dir():
        raise NotADirectoryError(root)

    readme = _has_file(root, "README.md", "README.rst", "README.txt", "README")
    contributing = _has_file(root, "CONTRIBUTING.md", ".github/CONTRIBUTING.md")
    security = _has_file(root, "SECURITY.md", ".github/SECURITY.md")
    license_file = _has_file(root, "LICENSE", "LICENSE.md", "LICENSE.txt", "COPYING")
    tests_dir = (root / "tests").is_dir() or (root / "test").is_dir()

    readme_text = ""
    for name in ("README.md", "README.rst", "README.txt", "README"):
        file = root / name
        if file.is_file():
            try:
                readme_text = file.read_text(encoding="utf-8", errors="replace").lower()
            except OSError:
                pass
            break

    guidance_files = [
        root / name
        for name in (
            "README.md", "README.rst", "README.txt", "README",
            "CONTRIBUTING.md", ".github/CONTRIBUTING.md",
            "docs/CONTRIBUTING.md", "docs/contributing.md",
            "docs/dev/contributing.rst", "docs/dev/contributing.md",
        )
    ]
    guidance_text = "\n".join(
        file.read_text(encoding="utf-8", errors="replace").lower()
        for file in guidance_files
        if file.is_file()
    )
    release_files = (
        "RELEASE.md", "RELEASING.md", "docs/RELEASE.md", "docs/RELEASING.md",
        "docs/community/release-process.rst", "docs/community/release-process.md",
    )
    release_text = ""
    for name in release_files:
        file = root / name
        if file.is_file():
            release_text += file.read_text(encoding="utf-8", errors="replace").lower()
    release_terms = ("release", "publish", "deploy", "version")
    has_release_guidance = any(term in readme_text for term in release_terms) or bool(release_text)
    has_test_guidance = any(term in guidance_text for term in ("pytest", "unittest", "tox", "nox", "run tests", "test suite"))

    checks = [
        ("readme", readme, "Project overview", "A README is present." if readme else "No README was found at the repository root.", "Add a README with purpose, installation, and a first working example."),
        ("contributing", contributing, "Contribution instructions", "Contribution guidance is present." if contributing else "No contribution guide was found.", "Document setup, checks, pull request expectations, and how to ask questions."),
        ("security", security, "Private security reporting", "A security policy file is present." if security else "No SECURITY.md was found.", "Add a private vulnerability reporting route. Do not ask people to post sensitive reports publicly."),
        ("license", license_file, "License clarity", "A license file is present." if license_file else "No recognized license file was found.", "Choose and add a license before inviting reuse or external contributions."),
        ("tests", tests_dir, "Test entry point", "A tests/ or test/ directory is present." if tests_dir else "No conventional tests/ or test/ directory was found.", "Document a reliable test command and keep it runnable by a new contributor."),
        ("test_guidance", has_test_guidance, "Test command documentation", "The README or contribution guide appears to mention how to run checks." if has_test_guidance else "No test command was detected in the README or contribution guide.", "Document the exact command contributors should run and what success looks like."),
        ("release_guidance", has_release_guidance, "Release handover", "The README or a release document mentions release steps." if has_release_guidance else "No release instructions were detected.", "Write down versioning, release steps, and required permissions so another maintainer can rehearse them."),
    ]
    results = [
        Finding(key, "present" if ok else "missing", title, detail, suggestion)
        for key, ok, title, detail, suggestion in checks
    ]
    results.extend([
        Finding("handover_drill", "manual", "Second-person handover drill", "A file scan cannot verify that another person can actually maintain the project.", "Ask someone unfamiliar with the repo to run tests, triage a routine issue, and follow release instructions. Record every point where they need private help."),
        Finding("access_recovery", "manual", "Access and recovery", "Repository permissions, account recovery, domains, and secrets are not inspected.", "Privately document who can recover critical accounts and rotate credentials. Never put credentials in this repository."),
    ])
    return results
