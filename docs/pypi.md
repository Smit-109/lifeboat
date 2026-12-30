# Lifeboat

Could a second maintainer run the tests and rehearse a release without asking you for help?

Lifeboat checks one local project directory for an overview, contribution and security guides, licensing information, test locations, and documented test and release steps. It points to files and lines worth reviewing and produces a checklist for a real handover.

## Run a review

Use Python 3.11 or newer. After installing the package, run the CLI from a trusted directory.

```sh
lifeboat ../project
lifeboat ../project --markdown > handover.md
lifeboat ../project --json > findings.json
```

Exit 0 means all enabled automated signals were found. Exit 1 means at least one signal was missing. Exit 2 indicates an invalid request or incomplete scan. Manual checks remain open even on exit 0.

The scanner uses only the standard library. It runs offline and never executes the target project's code. A documented command may be stale. Review the evidence before trying it, and check relative paths before sharing a report.

See the [project repository](https://github.com/Smit-109/lifeboat) for source, configuration, examples and the GitHub Action. Use the [issue tracker](https://github.com/Smit-109/lifeboat/issues) for non-sensitive feedback.
