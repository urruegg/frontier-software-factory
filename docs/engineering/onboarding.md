# Frontier Software Factory

## 1. Confirm the selected RP destination

For a new handover, first confirm that the selected destination is the approved
Frontier Software Factory repository for this customer/domain and that its
owner, visibility, classification and transfer policy are known. A Frontier
Envisioning 2.0.0 Requirements Package is the current input; do not begin by
acquiring unrelated loose files.

The [wiki reader journey](../wiki/README.md) gives the full route. The
[RP handover guide](../wiki/handover.md) gives the exact file map and command,
and the [intake contract](../intake/README.md) is authoritative.

Have the maintainer complete the [maintainer checklist](maintainer-setup.md).
The template does not provision GitHub settings, select customer policy or
authenticate a tenant.

## 2. Use this template

After the RP destination is confirmed, choose **Use this template** on the
approved GitHub.com or GitHub Enterprise Cloud host. Create the owner and
repository name under the existing governance process, and select visibility
separately from hosting. Customer baselines normally need a private repository.

Use the actual host and repository in GitHub CLI commands. GitHub identity is
not Microsoft 365 identity:

```powershell
gh auth login --hostname <github-host>
gh auth status --hostname <github-host>
git remote -v
```

The placeholders are examples, not runnable customer configuration.

## 3. Prepare repository tooling

Prerequisites: Git, Python 3.12+, Node.js 24 LTS with npm, and the chosen
Copilot host. Approve package sources, enterprise registries/proxies and
applicable licenses before restoring dependencies.

Windows PowerShell, from the repository root:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
npm ci --ignore-scripts --no-audit --no-fund
.\.venv\Scripts\python.exe -m tools.dev check
```

On Linux, use `.venv/bin/python` as the virtual-environment executable. The
check command does not install dependencies.

Do not run global installers or download a floating CLI during ordinary checks,
and do not automatically accept an EULA. If direct PyPI file downloads are
unavailable, a separately approved Microsoft public feed may be selected; never
disable TLS or silently change a global registry.

## 4. Verify coding-host discovery

Follow the [Superpowers smoke checks](superpowers.md) separately in VS Code,
Copilot CLI and the cloud coding agent. Repository files do not prove that a
host discovered or invoked a skill.

Cloud coding-agent setup installs development tools only. It must not
authenticate to Microsoft 365 or retrieve source artifacts.

## 5. Receive the 2.0 Requirements Package

Ask the producer for selected ordinary files, never a ZIP/TAR/7z package. Place
the unchanged Frontier Envisioning 2.0.0 revision under
`docs/intake/records/RP-YYYY-nnn/rN/`:

```text
package.json
package.md
receipt.json
attachments/
```

Name the protected-branch commit or ref explicitly and run:

```text
python -m tools.intake requirements-package docs/intake/records/RP-YYYY-nnn/rN --base-ref <commit-or-ref>
```

Review the JSON coverage output and any `RP_*` failure category. A later
revision is a new `rN` directory; do not modify a base-tree revision to make a
check pass. HTML is data-only and limited to passive inventoried mockups.

Add only the reviewed, unchanged revision to the intake pull request. Technical
receiver validation is followed by human Triage; it does not accept the
baseline, create an issue or Gate Spec, approve a build, or authorize release.

For a supplied Capability Baseline compatibility fixture only, validate without
persisting or emitting a baseline:

```text
python -m tools.intake capability-baseline <baseline.json> --package <record>/package.json
```

## 6. Submit the intake PR and continue human gates

Use the repository's pull-request process and follow the
[intake contract](../intake/README.md). Record the command, base ref, coverage
result and any human actions that were not performed.

Finish local verification with `python -m tools.dev check`. Offline results do
not approve, merge, release, change repository metadata, activate a host or
authenticate a tenant. A maintainer separately controls Triage, subsequent
gate/plan approval and release actions.

## Legacy compatibility: selected loose files and 1.x intake

The current 2.0 RP route does not remove historical evidence. When an approved
legacy compatibility case specifically requires loose files, follow
[Work IQ setup](workiq.md) in VS Code or Copilot CLI. Sign into the intended
Microsoft 365 user and tenant separately from GitHub and obtain any required
admin consent.

The tested VS Code 1.144.0 integrated hosted flow is blocked by OAuth-client
forwarding and callback incompatibilities. The native hosted profile is for
standalone Copilot CLI with the publisher's loopback callback; its presence
does not prove VS Code uses it. Alternatively select the reviewed local Work IQ
CLI-backed route explicitly. Never enable duplicate routes or loop retries.

Select one approved, non-sensitive SharePoint/OneDrive artifact for a live
smoke test. Confirm actual content and provenance; do not use an AI summary as
the source file. Do not transfer a customer baseline until classification and
the GitHub destination are approved.

For this legacy route, stage acquisition under `.factory-local/`, prepare only
reviewed artifacts and an intake record, and follow the compatibility procedure
in the [intake contract](../intake/README.md). The M1 RP receiver remains the
active route for new 2.0 handovers.

The historical Work IQ lock uses Microsoft's public package mirror; network
approval and source-verification limits are recorded in
[Work IQ setup](workiq.md).
