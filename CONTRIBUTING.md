# Contributing to Lifeboat

A small reproduction of a misleading finding is especially useful. Choose a [report template](https://github.com/Smit-109/lifeboat/issues/new/choose) and share a minimal synthetic tree, the rule key, expected result and observed result. Remove private names and paths. For security problems use [private reporting](SECURITY.md).

## Local development

From the trusted project root on Python 3.11+, run the suite with the standard library.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -e .
python -I -m unittest discover -s tests -v
lifeboat --help
lifeboat .
```

The self-scan should exit 0. On Linux or macOS, an offline alternative is `PYTHONPATH=src python3 -P -m unittest discover -s tests -v`. See the [quick start](docs/quickstart.md) for Windows.

## Review expectations

- Start from a failing synthetic example. Include both a match and a near miss. Keep original CLI keys and document any change to exit behavior.
- Keep input discovery in `inventory.py`, rule decisions in `checks.py`, caller settings in `config.py` and rendering in `cli.py`.
- Treat scanned content as untrusted. Avoid scanning recursively, importing code, executing commands, calling services or copying document text into reports.
- If wording or output changes, regenerate the three [sample reports](examples/) from `examples/starter` with the default, `--json` and `--markdown` formats. All three should exit 1.
- Describe trade-offs, known misses and the checks you actually ran. Keep CI read-only. A new rule needs a reproducible reason to change what a maintainer does next.

For releases, follow the [maintainer checklist](RELEASE.md).
