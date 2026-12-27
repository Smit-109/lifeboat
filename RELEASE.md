# Release checklist

This project is pre-release. Before publishing a release:

1. Confirm the version and update `src/lifeboat/__init__.py` and `pyproject.toml` together.
2. Run the commands in `CONTRIBUTING.md` on a clean checkout.
3. Review the diff and confirm no generated files, credentials, or private repository data are included.
4. Create a Git tag matching the version only after the package has been built and checked.
5. Record the release notes and installation instructions.

Publishing to PyPI or creating a GitHub release is not configured yet. A repository owner must decide and set up the publishing route.
