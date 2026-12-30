# Release and recovery

Lifeboat is an alpha. This checklist authorizes no publication. The release owner coordinates verification, a second maintainer rehearses the procedure and the repository owner approves each external step.

## Prepare a candidate

1. Start in a clean disposable checkout of the reviewed candidate. Verify the commit, green CI for Python 3.11–3.15, the private reporting route and a backup owner. Record any unsupported combinations.
2. Set the version once in `src/lifeboat/__init__.py`. Draft release notes covering rule changes, output schema, defaults, limitations and migration. Confirm package ownership and version availability on each intended index.
3. Follow [CONTRIBUTING](CONTRIBUTING.md). Check both the clean self-scan and the intentionally incomplete example. Run the local Action on a trusted branch and exercise advisory and failing paths before promoting it.
4. In a fresh build environment with the reviewed PyPA build frontend and Twine available, use a new, empty output directory. Never upload from a reused checkout's dist directory.

```sh
python -m build --outdir candidate
python -m twine check --strict candidate/*
python -m zipfile -l candidate/*.whl
python -m tarfile -l candidate/*.tar.gz
sha256sum candidate/*
```

Inspect both manifests, license, metadata and the rendered [package description](docs/pypi.md). The project README uses repository-relative links, so keep the package description self-contained with absolute URLs.

Verify links from the actual source archive. Use only the reviewed archive you just built and a fresh directory.

```sh
python -m tarfile -e candidate/*.tar.gz unpacked
(cd unpacked/lifeboat_oss-* && python -I -m unittest discover -s tests -p test_distribution.py -v)
```

Keep credentials, private notes, caches and unrelated artifacts out. The wheel should contain only Lifeboat and its distribution metadata. Check a clean installation in a second environment.

```sh
python3 -m venv .smoke
.smoke/bin/python -m pip install --no-index --no-deps candidate/*.whl
.smoke/bin/lifeboat --version
.smoke/bin/lifeboat .
.smoke/bin/lifeboat examples/starter --json
```

Expect exit 1 only on the last command. Compare with the sample JSON. Keep the commit, artifact hashes, build tool versions and checks together.

## Publish only with approval

- Get approval for a signed version tag, release notes and each destination. Confirm the exact commit and hashes again. Never replace an existing release in place.
- For PyPI, set up an owner-approved protected release environment with [Trusted Publishing](https://docs.pypi.org/trusted-publishers/). Limit identity-token permission to the deployment job. Rehearse on TestPyPI with separate settings before approving production. Neither route is configured here.
- For [Marketplace](https://docs.github.com/en/actions/how-tos/create-and-publish-actions/publish-in-github-marketplace), verify a unique listing name, repository scope, single root action metadata file, example using the reviewed SHA and owner acceptance of terms. Consider a dedicated action repository if necessary. The CLI can ship independently.
- Verify the public wheel from an empty environment and the pinned Action in a consenting consumer repository. Announce only verified combinations. Keep the last working SHA in the release notes.

## If something breaks

Stop promotion. Reproduce with a synthetic fixture. Direct users back to the prior verified package version or Action SHA, or disable the integration if none exists. With owner approval, yank an affected distribution, disclose impact through the appropriate channel and release a fixed version after regression tests. Never move an immutable tag. Use [private reporting](SECURITY.md) for suspected vulnerabilities.
