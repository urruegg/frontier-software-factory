# Frontier Software Factory

A customer-neutral repository template for turning an approved Frontier
Envisioning 2.0.0 outcome into a reviewed engineering handover and implementation
plan.

**One generated repository represents one customer/domain factory.** The
foundation supplies intake, coding-agent guidance, Superpowers, documentation
conventions and validation. It does not choose an application runtime, deploy
resources into a tenant or replace human approval.

## Current handover flow

```text
Frontier Envisioning outcome
  -> Frontier Envisioning 2.0.0 Requirements Package (RP)
  -> a Frontier Software Factory repository from this template
  -> an intake pull request containing the unchanged RP revision
  -> technical receiver validation
  -> human Triage and later approved engineering gates
```

Start with the [canonical wiki journey](docs/wiki/README.md). For the exact
ordinary-file layout, byte-preserving copy map and M1 receiver command, read the
[RP handover guide](docs/wiki/handover.md). The
[detailed intake contract](docs/intake/README.md) remains authoritative for
receiver semantics.

## Start here

1. Confirm the selected RP destination and follow
   [onboarding](docs/engineering/onboarding.md), including **Use this
   template**.
2. Read the [working agreement](AGENTS.md) and
   [contribution guidance](CONTRIBUTING.md).
3. Place the unchanged published RP revision in the prescribed intake record and
   open an intake pull request for human Triage.
4. Have a maintainer complete the
   [GitHub setup checklist](docs/engineering/maintainer-setup.md).
5. Use the [documentation routes](docs/README.md) for role-specific guidance.

Use Python 3.12+ and Node.js 24 LTS for repository tooling. From an activated
Python virtual environment, after explicit dependency setup:

```text
python -m tools.dev check
python -m tools.superpowers verify
python -m tools.workiq check-config
```

These are offline checks. They do not authenticate, install dependencies,
retrieve tenant data or prove live MCP activation. See
[verification boundaries](docs/engineering/verification.md).

## M1 Requirements Package receiver

The implemented M1 receiver validates one published Frontier Envisioning 2.0.0
Requirements Package revision without changing its bytes:

```text
python -m tools.intake requirements-package docs/intake/records/RP-YYYY-nnn/rN --base-ref <commit-or-ref>
python -m tools.intake capability-baseline <baseline.json> --package <record>/package.json
```

`--base-ref` names the protected-branch tree authoritative for prior RP
revisions. Supply ordinary selected files, never ZIP/TAR or other archives. The
first command produces a deterministic coverage report; the second validates a
compatibility fixture and does not persist or emit a Capability Baseline.
Successful validation does not accept the intake, create an issue, merge a pull
request or authorize a later Gate Spec. Human Triage and repository controls are
separate. See the [intake contract](docs/intake/README.md) and
[M1 ADR](docs/adr/0001-m1-receiver-decisions.md).

## Repository map

| Area | Responsibility |
|---|---|
| [`.github/`](.github/) | Copilot roles, factory skills, issue/PR templates and validation CI |
| [`.agents/`](.agents/) | Pinned upstream Superpowers and integrity metadata |
| [Documentation](docs/README.md) | Wiki journey, intake authority, decisions, specifications, plans and engineering guidance |
| [Shared infrastructure](infra/README.md) | Ownership and environment conventions; no provisioned resources |
| [Solutions](solutions/README.md) | Catalogue and boundaries for accepted solution units |
| [Tools](tools/) | Offline validation and explicit local diagnostics |
| [Tests](tests/) | Synthetic fixtures and foundation regression tests |

Supported coding surfaces are Copilot in VS Code, Copilot CLI and the Copilot
cloud coding agent. Discovery and live access must be checked per host.
Interactive Work IQ acquisition is optional and is not an unattended
cloud-agent job.

## Hosting and data

The template targets GitHub.com and customer GitHub Enterprise Cloud hosting,
including customer-specific hostnames. Enterprise Server is not in this scope.
Cloud hosting does not imply public repository visibility.

Keep the template customer-neutral. Before transferring any artifact, approve
its classification, destination visibility and transfer policy. Normally
customer baselines belong in a private repository. Never commit credentials,
account caches, raw workshop transcripts or personal records. See
[security and data handling](SECURITY.md).

The [foundation design](docs/specs/2026-11-10-factory-foundation-design.md),
[implementation plan](docs/plans/2026-11-10-factory-foundation-implementation.md)
and [implementation evidence](docs/reviews/2026-11-10-foundation-evidence.md)
record scope, execution and observed boundaries.

## License

See [LICENSE](LICENSE). Vendored Superpowers retains its upstream license and
notices; Work IQ has separate package/service terms.
