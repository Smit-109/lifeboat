# Lifeboat continuity check

3 present | 4 missing | 3 manual
Signals need human review. A clean scan cannot prove handover readiness.

## Project overview (present)

Found a nonblank root README.
Evidence: `README.md`

## Contribution guide (present)

Found a CONTRIBUTING document in a supported location.
Evidence: `CONTRIBUTING.md`

## Security policy file (missing)

Did not detect a nonempty SECURITY file.

- [ ] Look for an organization policy. Document and verify a private reporting route.

## License file (missing)

Did not detect a recognized nonempty root license file.

- [ ] Confirm reuse terms with the rights holders and include the appropriate license.

## Test layout (missing)

Did not detect a conventional test directory or root test filename.

- [ ] Identify the test location. For a monorepo, scan each package separately.

## Test instructions (present)

Found a recognized test command in contributor documentation.
Evidence: `README.md:5`

## Release handover (missing)

Did not detect a named release guide or release instruction.
Searched: `CONTRIBUTING.md`, `README.md`

- [ ] Write a RELEASE.md covering versioning, permissions, publishing and rollback.

## First use (manual)

File presence cannot establish that setup works.

- [ ] Have a newcomer follow the README in a clean environment and reproduce the first example.

## Second-person handover drill (manual)

Documentation cannot establish that a backup maintainer can take over.

- [ ] Ask a second person to run tests, triage an issue and rehearse a release without publishing. Record where they needed help.

## Access and recovery (manual)

Account ownership, private reporting channels and permissions are outside this scan.

- [ ] Privately verify backup owners, recovery and credential rotation. Keep secrets out of reports.
