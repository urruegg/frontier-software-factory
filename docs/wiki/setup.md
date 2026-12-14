# Set up a factory repository

- **Version:** 1.0
- **Date:** 2026-12-14
- **Author:** Frontier Software Factory maintainers
- **Status:** Current first-use guidance
- **Scope:** Destination choice, template creation, maintainer controls, and local tooling
- **References:** [Wiki home](README.md), [Onboarding](../engineering/onboarding.md), [Maintainer setup](../engineering/maintainer-setup.md), [Work IQ guidance](../engineering/workiq.md)

[Wiki home](README.md) · [Overview](overview.md) · [Handover](handover.md)

## 1. Confirm the destination

Before transfer, confirm for the intended Caldova Industrial AG delivery:

- the approved GitHub.com or GitHub Enterprise Cloud host and owner;
- the repository name, visibility and data classification;
- the exact RP identity, revision, selected files and sharing approvals;
- the responsible maintainer and the protected-branch ref used for
  immutability checks.

Repository naming and visibility are independent choices. “Use this template”
does not name, configure, authorise, classify or provision a destination.
Customer baselines normally require a private repository under the applicable
governance process.

## 2. Use this template

On the approved host, select **Use this template** and create the repository
under the confirmed owner and name. Do not assume GitHub identity equals
Microsoft 365 identity. Use the actual host in GitHub CLI commands:

```powershell
gh auth login --hostname <github-host>
gh auth status --hostname <github-host>
git remote -v
```

The maintainer then completes the
[maintainer checklist](../engineering/maintainer-setup.md), including the
organisation-specific controls already approved for that repository. This
setup is separate from intake Triage, code approval, merge, release and any
tenant or service configuration.

## 3. Prepare offline tooling

Prerequisites are Git, Python 3.12+, Node.js 24 LTS with npm, and the chosen
Copilot host. Package sources, enterprise registries or proxies, and licences
need separate approval.

From the repository root on Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
npm ci --ignore-scripts --no-audit --no-fund
.\.venv\Scripts\python.exe -m tools.dev check
```

On Linux, use `.venv/bin/python`. The check does not install dependencies.
Do not globally install a floating CLI, disable TLS, silently change package
sources or automatically accept an end-user licence.

## 4. Verify Copilot host discovery

Repository files do not prove a Copilot host discovered or invoked a skill.
Run the separate [Superpowers smoke checks](../engineering/superpowers.md) for
the selected VS Code, Copilot CLI or cloud coding-agent host. Keep host setup
apart from GitHub template controls and from Microsoft 365 authentication.

## 5. Choose the acquisition route

For a new Envisioning 2.0.0 handover, receive the reviewed ordinary RP files and
follow the [handover guide](handover.md). ZIP, TAR, 7z and other archives are
not intake routes.

Work IQ is an optional interactive acquisition route for specifically approved
legacy loose-file cases, not the normal 2.0 RP route. Follow
[Work IQ guidance](../engineering/workiq.md), authenticate to the intended
Microsoft 365 user and tenant separately, obtain required consent, and verify
actual selected content and provenance. Do not use an AI summary as source
evidence or transfer a baseline before classification and destination approval.

## 6. Start the intake branch

Create a new branch under the repository's normal process. Add only the
reviewed, unchanged RP revision in the receiver layout and use an explicit
protected-branch commit or ref for validation. The receiver does not create the
branch, PR, issue or review evidence.

Next: [Receive the Requirements Package](handover.md)
