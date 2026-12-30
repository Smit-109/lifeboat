# Run a handover review

## First run

Use Python 3.11 or newer in a trusted Lifeboat checkout. For this pre-release, install from the checkout. Package builds may fetch build dependencies. The scanner itself works offline.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install .
lifeboat --version
lifeboat examples/starter
```

In Windows PowerShell, activation is optional.

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install .
.\.venv\Scripts\lifeboat.exe examples\starter
```

Expect three present, four missing and three manual findings. To audit your own project, point the installed CLI at one local root. Keep the working directory and Python environment trusted. Do not run Python from inside an unfamiliar checkout.

```sh
lifeboat ../project
lifeboat ../project --markdown > handover.md
lifeboat ../project --json > findings.json
```

Shell redirection overwrites existing files. Use fresh output names outside the target. In automation, handle exit 1 explicitly. An incomplete scan can still produce a useful report with exit 2. Invalid inputs instead give a diagnostic on stderr. JSON remains a list with `key`, `status`, `title`, `detail`, `suggestion` and an added `evidence` array of relative paths, optional line numbers or skip reasons. Match on key and status, allow extra fields and new manual prompts, and handle `unknown` before `missing`.

## Rehearse the handover

1. Read the evidence in [the example checklist](../examples/report.md). The documented command might be broken. For a project you trust, have a newcomer reproduce the first example and tests in a clean environment. Never run commands just because a report found them.
2. Ask a second person to triage a sample bug, locate the release process and walk through a dry run. Stop before any upload, tag, notification or signing. Ask them to explain what they would do after a broken release.
3. Verify privately that a backup can access the required systems, receive private reports and recover accounts. Avoid recording names, credentials, recovery codes or infrastructure details in shared reports.
4. For each blocker, write down the task, missing instruction, responsible role and retest date. Fix one blocker, repeat the task without coaching and record what changed. Keep the marked-up copy separate from future exports.

## Configure the scope

```sh
lifeboat examples/starter --config examples/policy.toml
lifeboat ../project --skip tests --exclude docs/community
```

For an unconventional project, create a trusted TOML file and select it with `--config PATH`. All keys are optional. Only include extra guides that actually exist.

```toml
skip = ["release_guidance"]
exclude = ["docs/community", "docs/TESTING.md"]
guides = ["handbook/local-checks.md"]
```

- `skip` disables named automated rules, which stay visible as `skipped`. Keep at least one enabled. A skipped check may still share an input with another check. Use exclusions to prevent reading a path.
- `exclude` ignores exact, case-insensitive paths and their descendants. Repeat CLI flags to extend the file settings. No glob patterns.
- `guides` adds text inputs for test and release command matching. It does not establish the presence of a designated CONTRIBUTING or release file.
- Use paths relative to the target with forward slashes, simple ASCII letters, digits, underscores, dots, pluses and hyphens. No absolute paths or parent components. Keep the TOML within 64 KiB, 32 guides and 128 exclusions. Only use policies you trust.

## Detection boundaries

| Key | Detection |
| --- | --- |
| `readme` | Nonblank root README |
| `contributing`, `security` | CONTRIBUTING text or a nonzero-size SECURITY file |
| `license` | Nonzero-size root LICENSE, LICENCE, COPYING or common variants such as LICENSE-MIT and MIT-LICENSE |
| `tests` | test, tests, spec, `__tests__`, src/test, src/tests or test_suite/tests directories, or selected root Go, Python and JS/TS test names |
| `test_guidance` | Command-like text such as `python -m unittest`, `pytest`, `npm test`, `go test`, `cargo test`, `make check` or `./gradlew test` |
| `release_guidance` | A nonblank RELEASE, RELEASING, release process or checklist document, or phrases such as “cut a release” and “npm publish” |

Document basenames are matched case-insensitively at the root and in `.github`, `docs`, `docs/dev` and `docs/community`. Extensions include md, rst, txt, rdoc, adoc, markdown or none. Command searches include the root README, contribution, TESTING, DEVELOPMENT and HACKING guides. License and security checks only inspect file metadata. File contents and absolute roots are omitted from reports. Relative names can still be sensitive.

Use a stable local tree. The scanner skips linked entries beneath the chosen root and special files. Text reads are limited to 512 KiB each, with a combined budget of 4 Mi characters and a cap on matching paths. Invalid UTF-8 is replaced and NUL bytes indicate unsupported input. An unreadable candidate without a better match can lead to `unknown`. Scan each package in a monorepo separately. The scanner cannot check external links, inherited organization policies, arbitrary languages, access rights or command correctness.

## GitHub Actions

Use this template **after** the Action is available at a reviewed commit. Replace `REVIEWED_FULL_SHA` before use. It assumes Linux, Bash, Python 3.11+ and the checked-out repository at the workspace root.

```yaml
name: handover
on: [pull_request]
permissions:
  contents: read
jobs:
  review:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1
        with:
          persist-credentials: false
      - uses: actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0
        with:
          python-version: '3.14'
      - uses: Smit-109/lifeboat@REVIEWED_FULL_SHA
        with:
          fail-on-missing: 'false'
```

The Action runs the trusted scanner in isolated Python, without installing anything from the target. It appends results to the job summary, which shares the report with people who can view that run. Set `fail-on-missing` to `'true'` after reviewing gaps. Errors always fail. For custom policies use the CLI with a trusted policy file. Avoid privileged triggers, secrets and running a target checkout as an action.
