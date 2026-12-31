# Lifeboat

**Could another maintainer take over tomorrow?** Lifeboat finds the documents a backup maintainer would need, points to the lines that look like test or release commands, and turns the gaps into a handover checklist.

Run it on a local directory with Python 3.11+. The scanner uses only the standard library. No Git history, account, network calls, telemetry or execution of the project under review.

## Try it in a checkout

From a trusted checkout of this version of Lifeboat, run the included example without installing anything.

```sh
PYTHONPATH=src python3 -P -m lifeboat examples/starter
```

The example intentionally exits **1**. Its README documents a test command even though the example contains no test suite. This excerpt is from the [actual terminal report](examples/report.txt).

```text
[ok] Test instructions
    Found a recognized test command in contributor documentation.
    Evidence: README.md:5

[todo] Release handover
    Did not detect a named release guide or release instruction.
    Searched: CONTRIBUTING.md, README.md
    Next step: Write a RELEASE.md covering versioning, permissions, publishing and rollback.
```

## Install the CLI

This is an alpha source distribution. From the Lifeboat directory, use a virtual environment.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install .
lifeboat .
lifeboat ../another-project --markdown > handover.md
lifeboat ../another-project --json > findings.json
```

See the [quick start](docs/quickstart.md) for Windows, configuration and a rehearsal. View the generated [Markdown checklist](examples/report.md) and [JSON array](examples/report.json).

## Read the report

| Signal | What to verify |
| --- | --- |
| README and contribution guide | Can someone set up the project and submit a change? |
| Security and license files | Does private reporting work? Are reuse terms clear? |
| Test location and documented command | Can a newcomer reproduce the expected result? |
| Release guide or instructions | Can a backup maintainer rehearse publishing and recovery? |

A match is a clue. Check the cited path or line. A directory may be empty, a guide may be stale, and a missing file may be covered by a shared policy. The three manual checks always remain open for people to verify. There is no health score.

| Exit | Meaning |
| --- | --- |
| 0 | All enabled automated signals found |
| 1 | At least one signal missing |
| 2 | Invalid arguments, inaccessible input or unresolved evidence. Check stderr and any `unknown` findings first. |

Run `lifeboat --help` for options. Try `lifeboat . --skip release_guidance` for a project that never ships. Use [explicit TOML settings](docs/quickstart.md#configure-the-scope) for exclusions and custom guides. No policy is loaded from the target automatically.

## Use in a pull request

The [composite Action](action.yml) writes a Markdown job summary. Start in advisory mode. Read the [integration guide](docs/quickstart.md#github-actions) before enabling a required check. This local revision needs a reviewed public commit before other repositories can pin it.

## Project

- [Contribute](CONTRIBUTING.md) or [report a security problem privately](SECURITY.md).
- Read the [field evaluation](docs/evaluation.md), [roadmap](ROADMAP.md) and [release procedure](RELEASE.md).
- [MIT license](LICENSE)
