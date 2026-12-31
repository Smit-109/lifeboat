# Thirty days to test the handover workflow

The hypothesis is that a second person using the checklist can find and resolve a blocker before a maintainer steps away. The baseline is a human review of the README and community files. A useful outcome is a task that someone can repeat unaided. Counts of files, stars or downloads cannot establish that outcome.

All outreach, public changes, registry setup and releases require owner approval. These are proposed experiments. No participating projects are implied.

| Days | Work | Decision and evidence |
| --- | --- | --- |
| 1–5 | Review the alpha and [public fixtures](docs/evaluation.md). Run CI and the packaging checklist. Rehearse a small Python project using only its existing docs, then add the checklist. | Record which instructions were hard to find and whether the report added anything. Fix misleading recommendations before inviting users. |
| 6–12 | With permission, invite up to five volunteers through Python packaging, Node CLI or Go library maintainer groups and local research software engineering communities. Seek single-maintainer libraries adding a backup, student teams rotating leads and small projects nearing a release. | Offer an offline trial with no repository upload. Ask what they tried, which finding was wrong, and where they still had to ask for help. Use the [feedback template](.github/ISSUE_TEMPLATE/feedback.md) only for sanitized public feedback. |
| 13–19 | Turn recurring misses into small synthetic regression tests. Ask willing teams to repeat the blocked task with a different contributor. Trial the Action as advisory on a consenting project. | Compare manual review with checklist-assisted review. Record new blockers found, false alarms, fixes and repeat attempts. Keep the Action optional if noise outweighs value. |
| 20–25 | Have a backup maintainer build a wheel and rehearse recovery. Review package name, license, long description and trusted-publisher setup. Validate pinned Action installation, summary visibility and failure modes. | Follow the [release gates](RELEASE.md). Seek approval for a TestPyPI rehearsal only after local checks. Defer Marketplace if no team wants recurring CI or if a separate Action repository would be a maintenance burden. |
| 26–30 | Review consented evidence, regressions and maintenance effort. Decide whether to publish an alpha, repeat the pilot or narrow scope. | Favor repeat use and independently completed tasks. If nobody returns, ask why before adding more rules. Publish only aggregate findings with permission. |

## Measurement and maintenance

Use an opt-in tally of distinct participating projects, completed drills, reported blockers, confirmed fixes, successful repeat attempts and misleading findings per rule. Record denominators, unknown outcomes and whether each observation is self-reported. Separate one-off trials from repeat use. A public integration or a downstream change may be cited with permission. A local scan of someone else's repository is test coverage only.

Keep the CLI free of telemetry. Do not request source, logs, account names, secrets, IPs or raw reports. Delete private trial notes after the 30-day review unless retention was agreed. Explain that public issues remain public. Avoid publishing small groups that identify a participant.

Reserve a weekly triage slot for rule disputes and dependency updates. Escalate security reports privately. Assign a release owner and backup before publication, revisit support with each Python release, and batch routine changes monthly only when warranted. Record compatibility changes and maintain regression fixtures for accepted rule changes.
