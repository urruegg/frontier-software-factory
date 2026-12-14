# Move from accepted handover to engineering

- **Version:** 1.0
- **Date:** 2026-12-14
- **Author:** Frontier Software Factory maintainers
- **Status:** Current engineering journey
- **Scope:** Human-gated states after M1 and before release
- **References:** [Wiki home](README.md), [Repository Superpowers method](../engineering/superpowers.md), [Factory development loop](../../.github/skills/factory-dev-loop/SKILL.md), [Intake contract](../intake/README.md)

[Wiki home](README.md) · [Contracts](contracts.md) · [Troubleshooting](troubleshooting.md)

## Separate states, separate evidence

A passing M1 result is not an accepted engineering baseline by itself. Advance
through each state only when its own accountable decision is recorded:

| State | Entry evidence | Required decision or action |
|---|---|---|
| Accepted handover | Unchanged RP revision, selected `--base-ref`, passing receiver report and complete receipt | Human Triage decides disposition and whether the supplied package may proceed |
| Specification | Accepted handover and resolved blocking questions | A person approves a testable specification; schema acceptance is not design approval |
| Approved plan | Approved specification, bounded ownership and dependencies | A person approves tasks, exact file boundaries, acceptance criteria and verification commands |
| Test-first implementation | Approved plan | Add or observe a focused failing test, implement the smallest complete change, then make it pass |
| Review and verification | Passing focused tests and full applicable gates | Record actual commands and results; an independent read-only reviewer assesses the approved scope and outstanding gaps |
| Release | Reviewed implementation and explicit maintainer decision | Merge, tag, release, publish or deploy remain separately authorised human actions |

Human Triage, Gate Spec, implementation permission and release permission are
not interchangeable. Work Package acceptance coverage does not create issues,
assign work or bypass repository controls. A supplied Capability Baseline used
in M1 remains a validation fixture, not an accepted or emitted engineering
baseline.

## Repository-local method

Use the [repository-local Superpowers guidance](../engineering/superpowers.md)
with the [factory development loop](../../.github/skills/factory-dev-loop/SKILL.md).
The workflow keeps source requirements connected to tasks and observed results,
uses test-first development, debugs root causes and verifies before handoff.
Mark criteria without sufficient evidence `Not assessed`; never infer live
acceptance or human approval from metadata, hashes or local commands.

Coding policy and runtime business-agent contracts are separate. Repository
instructions govern how maintainers change this codebase. Solution contracts
must separately define any runtime identity, permissions, refusal policy, write
envelope and evaluation criteria.

## Evidence at handoff

For each implemented criterion, retain the source, task, exact command and
observed result. For a receiver change, also retain the selected `--base-ref`,
full package result and sanitised evidence. If review cannot independently
inspect the actual change and results, record that review need as outstanding;
do not claim independent approval.

Native Wiki publication is outside this lifecycle. These pages are canonical
repository source only. Publication requires a separate exact-commit,
maintainer-controlled process and evidence from the remotely rendered Wiki.

Next: [Troubleshoot receiver diagnostics](troubleshooting.md)
