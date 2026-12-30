# Security policy

For suspected vulnerabilities, use [GitHub private vulnerability reporting](https://github.com/Smit-109/lifeboat/security/advisories/new). If unavailable, request a private contact route from the maintainer without sharing technical details publicly. Never include sensitive material in public issues, pull requests or sample reports.

Include the Lifeboat revision, platform, impact and a minimal synthetic reproduction. Do not send real credentials or private project files. During the alpha, fixes target the current development branch.

## Trust boundary

Use a trusted scanner, interpreter and policy. Scan a static local copy from outside the target. The scanner reads conventional names and bounded documentation. It does not run hooks, install target dependencies, resolve links in documents, request account information or send telemetry. Reports expose relative paths and findings. Job summaries are visible to workflow readers. Review before sharing.

File checks cannot isolate a filesystem modified concurrently, special mounts or a compromised interpreter. Use a read-only snapshot or a sandbox when those risks apply. Treat all command matches as unverified text. The tool does not certify security, licensing, ownership or recovery.
