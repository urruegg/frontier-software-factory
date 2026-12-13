# SPRINT-001 - M1 compatible receiver

| Field | Value |
|---|---|
| Version | 0.1 |
| Date | 2026-12-13 |
| Status | Design and implementation plan approved 2026-12-13; implementation in progress |
| Issue | [Factory #2](https://github.com/urruegg/frontier-software-factory/issues/2) |
| Idea | [M1 receiver intake](../ideas/2026-12-13-m1-compatible-receiver.md) |
| Design | [M1 receiver design](../specs/2026-12-13-m1-compatible-receiver-design.md) |
| Plan | [M1 receiver plan](../plans/2026-12-13-m1-compatible-receiver-plan.md) |
| Companion | [Frontier Envisioning #131](https://github.com/urruegg/frontier-envisioning/issues/131) |
| Owner | `@urruegg` |

## Outcome

Prove that one published Frontier Envisioning 2.0.0 Requirements Package can be
received unchanged and with auditable revision, schema, coverage and attachment
checks.

## Work items

| Item | Acceptance | Dependencies | State |
|---|---|---|---|
| M1-01 Record decisions | D-1-D-11 represented as customer-neutral ADRs; HVE Core not adopted | [#2] | Draft |
| M1-02 Rename terminology | Current standard text says Software Factory; historical evidence preserved | M1-01 | Draft |
| M1-03 Vendor contracts | Three exact `v2.0.0` schemas and a verified SHA-256 lock | M1-01 | Draft |
| M1-04 RP intake | Valid/invalid RP, receipt, inventory, projection, supersession and coverage cases | M1-03 | Draft |
| M1-05 Opaque mockups | HTML safety checks; no render/execute path | M1-04 | Draft |
| M1-06 MAI pin | Every custom-agent profile and delegated-work instruction pins `mai-code-2`; offline test | M1-01 | Draft |
| M1-07 Verification | Focused red/green evidence and `python -m tools.dev check` pass | M1-04-M1-06 | Draft |

Human-only follow-up remains outside the sprint: close PR #1, change repository
metadata, create/tag/publish `v0.2.0`, approve, merge or assign protected labels.
