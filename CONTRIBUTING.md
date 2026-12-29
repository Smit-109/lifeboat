# Contributing

Issues and pull requests are welcome. Keep checks explainable, local by default, and explicit about what they cannot verify. Do not add network access, repository code execution, telemetry, or collection of account secrets without a proposal and review.

## Setup and checks

Use Python 3.11 or newer. From the repository root install Lifeboat in editable mode, then run the checks:

```sh
python3 -m pip install -e .
python3 -m unittest discover -s tests -v
python3 -m lifeboat --help
python3 -m lifeboat .
```

For behavior changes, include a synthetic regression test and update the README. Keep tests independent of GitHub accounts, network access, and real credentials.
