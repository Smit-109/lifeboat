# Lifeboat

Lifeboat is a local-first continuity checklist for open-source repositories. It spots missing project guidance and gives maintainers a short list of handover questions to rehearse with another person.

This early version checks repository files and README text only. It does not access the network, execute repository code, inspect GitHub permissions, evaluate code quality, or prove that a project is healthy.

## Requirements

Python 3.11 or newer. The runtime uses only the Python standard library.

## Run from source

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -e .
lifeboat /path/to/repository
```

Windows PowerShell activation uses `.venv\Scripts\Activate.ps1`.

For machine-readable output:

```sh
lifeboat /path/to/repository --json
```

Exit code is `1` when documentation gaps are found and `0` when all automated checks pass. Manual checks are always shown and do not change the exit code.

## What it checks

- README, contribution guidance, security reporting instructions, and license file
- A conventional `tests/` or `test/` directory
- Whether the README, contribution guide, or common release documents mention test and release instructions
- Human handover and access recovery prompts that require a real drill

The text checks are intentionally simple and may miss valid documentation in unusual locations or wording. Review each result. Lifeboat must not be used to publish credentials or private account recovery details.

## Development

Install the project in editable mode, then run the checks:

```sh
python -m pip install -e .
python -m unittest discover -s tests -v
python -m lifeboat --help
python -m lifeboat .
```

See [CONTRIBUTING.md](CONTRIBUTING.md), [SECURITY.md](SECURITY.md), and [ROADMAP.md](ROADMAP.md).
