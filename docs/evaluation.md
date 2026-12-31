# Continuity scanner evaluation

Checked on 2026-12-30. Results describe local file signals in specific snapshots. No project participated in a trial, and these scans provide no adoption evidence.

## Starting point

The original [scanner](https://github.com/Smit-109/lifeboat/blob/dadf76942cf8235747b647257a486fe0e7163c45/src/lifeboat/checks.py) combined discovery, text matching and advice. Four tests passed, the self-scan exited 0 and JSON was a list. It already offered useful manual prompts, a console entry point, a standard-library runtime, contributor and security documents, Dependabot and a pinned single-version workflow.

| Finding in the original | Change and verification |
| --- | --- |
| High. Lines 16–17 and 32–55 followed links and read documents without size limits. | Skip links and special files, cap text reads and report unresolved input. Test file and directory links, FIFO, unreadable files and oversized inputs. |
| High. Lines 60–68 accepted version or release text and arbitrary substrings like “tox” in “nontoxic”. | Search for command-shaped text or a designated release guide. Preserve line references for verification. |
| Medium. Lines 26–30 and 42–55 disagreed about where contribution guides live. Case and layout assumptions hid real files. | Discover inputs once and use the same paths for presence and content checks. |
| Medium. Reports gave no location for a match. Unusual projects had no way to explain exceptions. | Use relative evidence, explicit exclusion and skip settings, a Markdown checklist and clear incomplete-scan handling. |

## Product choice

[GitHub community profiles](https://docs.github.com/en/communities/setting-up-your-project-for-healthy-contributions/about-community-profiles-for-public-repositories) already cover conventional files. [Repolinter](https://github.com/todogroup/repolinter) supported configurable repository linting, JSON and Markdown before being archived in February 2026. [OpenSSF Scorecard](https://scorecard.dev/) assesses security risk. [GrimoireLab](https://grimoirelab.org/) analyzes software development activity. Another aggregate score or generic lint engine would add little.

Lifeboat focuses on the handover itself. A maintainer can review the evidence locally, give a concrete set of tasks to a backup and keep access details private. The test is whether this changes a handover outcome compared with reading the docs unaided. That remains unproven.

The implementation separates bounded input discovery, explicit TOML policy, rule decisions and report formatting. Python 3.11 includes TOML support. The package needs no runtime dependencies. The build backend is setuptools, and CI retains two SHA-pinned actions with read access and no persisted checkout credentials. The composite Action uses Bash and isolated Python. This reduces setup and avoids a token-bearing service, at the cost of limited repository context. Build dependencies still need review at release time.

## Public snapshot comparison

Both CLIs ran with defaults on identical directories. Each link identifies the GitHub revision used. The baseline was the file tree at `96afbaf`, identical to public `dadf769`. The new results use the code accompanying this document. Seven automated rules per project produced **37 missing signals before and 23 after** out of 84. No new scan returned an incomplete result. This is a convenience sample used to develop rules. Counts measure behavior changes, not precision or project health.

| Snapshot | Old missing | New missing | Remaining rule keys | Test evidence |
| --- | ---: | ---: | --- | --- |
| [BurntSushi/ripgrep](https://github.com/BurntSushi/ripgrep/tree/496a9db8afade4e21334133af92fabff15f7cf4e) | 1 | 1 | security | README.md:513 |
| [bats-core/bats-core](https://github.com/bats-core/bats-core/tree/76427d91811320feb57b36edb6107ef6791af692) | 2 | 0 | None | README.md:68 |
| [expressjs/express](https://github.com/expressjs/express/tree/2b40687138943154feb41dbf378b3c795db54c72) | 5 | 3 | contributing, security, release_guidance | Readme.md:148 |
| [gin-gonic/gin](https://github.com/gin-gonic/gin/tree/83c3daf63456e7c05774e27678c345cad2f11a8d) | 3 | 3 | security, test_guidance, release_guidance | — |
| [google/gson](https://github.com/google/gson/tree/e44a74aa314719656369f5f6773fe0d358f8a8cd) | 4 | 3 | contributing, security, tests | README.md:95 |
| [jqlang/jq](https://github.com/jqlang/jq/tree/8e20d6de0c7de671498997534881d71a88ea0ca4) | 2 | 2 | contributing, release_guidance | README.md:53 |
| [pallets/click](https://github.com/pallets/click/tree/fb0a8e1a6283e5267478120a6cc0a01909fff3b0) | 3 | 2 | security, release_guidance | docs/contributing.md:14 |
| [psf/requests](https://github.com/psf/requests/tree/c184a0aa7339f34552864ca8adcd1b9b5191e9ea) | 0 | 1 | test_guidance | — |
| [ruby/rake](https://github.com/ruby/rake/tree/09a299d8f43047b7685a65e1862163a23581346a) | 6 | 2 | security, release_guidance | CONTRIBUTING.rdoc:19 |
| [serde-rs/serde](https://github.com/serde-rs/serde/tree/8efca92505350244fc238dedb719d9d28b00bb21) | 3 | 2 | security, release_guidance | CONTRIBUTING.md:34 |
| [sindresorhus/slugify](https://github.com/sindresorhus/slugify/tree/99b35c2b0d6ccfad2b96ba9ce6997c6365b9a4b7) | 7 | 3 | contributing, test_guidance, release_guidance | — |
| [spf13/cobra](https://github.com/spf13/cobra/tree/7e347144575b042e329f09a3d14110197f6d293a) | 1 | 1 | release_guidance | CONTRIBUTING.md:35 |

### What changed after inspecting the evidence

- The original scanner missed Express’s mixed-case README, Click’s contribution file, root Go tests, Rake’s RDoc files and several license variants. It credited release guidance for badges and version strings in projects such as Gin and Serde. The revised scanner flags those release signals for review.
- An early revision matched prose at Bats README line 22 and a heading at Rake CONTRIBUTING line 8. After tightening command patterns, the evidence moved to the commands on lines 68 and 19. A separate correction recognizes isolated Python test invocations and [Maven verification](https://maven.apache.org/guides/introduction/introduction-to-the-lifecycle.html) in Gson.
- Express links to shared contribution and security guidance. Gson links to an organization guide and has nested tests under `gson/src/test`. A root-only check misses these, so treating each missing signal as a project deficiency would create false alarms. Scan the module separately and check shared policies manually.
- Requests tells contributors to run tests but a specific supported invocation was absent from the inspected guidance. Click documents a stress run. Rake’s default task may change. These signals cannot prove which command provides sufficient coverage. A named guide can contain only a placeholder, and the scanner cannot establish whether a reporting channel works.

### Method and limits

Resolve each public HEAD to a commit, download its GitHub tar archive by SHA, validate relative paths, and copy only directories and regular files under 5,000,000 bytes to a temporary directory outside the Python import path. No target scripts, dependency installers, Git hooks, tests or build systems ran. The copy omitted 28 entries across Bats, Requests, ripgrep, Serde and jq, including links. Archive omissions, submodules and organization defaults can change results relative to a checkout.

From a trusted directory, run each reviewed scanner with `lifeboat /path/to/snapshot --json`, keep exits 0 and 1, count only `missing` keys and inspect command line references in the original text. Compare the same snapshots, without custom settings. The sample spans Python, JavaScript, Go, Rust, C, Ruby, Java and Bash. There was no independent labeling, timing benchmark or real handover in this evaluation.

## Local verification record

On 2026-12-30, the original four tests passed on Linux with CPython 3.14.4. The updated suite ran 31 tests on each of CPython 3.11.16, 3.12.16 and 3.14.4, including exact reproduction of all three example reports. All passed. The self-scan returned 0, the starter example returned 1 and the linked-file fixture returned 2. The nested Gson module reported a test directory when scanned separately.

A clean copy built a source archive with setuptools 84.2.1, then a wheel from the archive. Metadata, entry point, license and contents were checked, and the suite passed against the unpacked wheel on the same three interpreters. Ruff lint and formatting passed. The parsed composite shell step ran locally with six cases covering a complete project, advisory and strict gaps, an invalid option, a missing target and an unreadable binary document.

This was self-review. Python 3.13 and 3.15 are in the CI matrix but unavailable locally. Hosted CI, Windows, a fresh pip installation, Twine validation, registry publication, independent review and a second-person drill remain unverified. The Action pins were checked against the upstream [checkout tag](https://api.github.com/repos/actions/checkout/git/ref/tags/v7.0.1) and [setup-python tag](https://api.github.com/repos/actions/setup-python/git/ref/tags/v7.1.0). No comprehensive dependency advisory audit was performed.

The build minimum is setuptools 84.1.0 after checking upstream advisories about [package downloads](https://github.com/pypa/setuptools/security/advisories/GHSA-5rjg-fvgr-3xxf), [macOS source manifests](https://github.com/pypa/setuptools/security/advisories/GHSA-h35f-9h28-mq5c) and [legacy Windows wheel installation](https://github.com/pypa/setuptools/security/advisories/GHSA-xmj3-9gf7-h52w). These concern packaging tools. The scanner never installs a scanned project. [PyPI metadata for the tested backend](https://pypi.org/pypi/setuptools/84.2.1/json) listed no vulnerabilities on the check date. Recheck before shipping.
