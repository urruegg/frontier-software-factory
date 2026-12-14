# Envisioning-to-Factory documentation and wiki

| Field | Value |
|---|---|
| Version | 0.1 |
| Date | 2026-12-14 |
| Status | Design and implementation plan approved 2026-12-14; implementation in progress |
| Issue | [Factory #4](https://github.com/urruegg/frontier-software-factory/issues/4) |
| Design | [Documentation design](../specs/2026-12-14-envisioning-to-factory-documentation-design.md) |
| Plan | [Documentation implementation plan](../plans/2026-12-14-envisioning-to-factory-documentation-plan.md) |
| Sprint | [SPRINT-002](../sprints/SPRINT-002-envisioning-to-factory-documentation.md) |
| Owner | `@urruegg` |

## Problem and outcome

The repository now validates a published Frontier Envisioning 2.0.0
Requirements Package, but the primary documentation still opens with legacy
Agent Factory and loose-file intake language. A solution engineer cannot yet
follow one detailed route from an Envisioning outcome folder into a new
customer/domain factory.

The outcome is a complete reader journey with a customer-neutral explanation of
the producer/receiver seam, the generated repository start, the intake pull
request, the human Triage boundary, implementation evidence and the Capability
Baseline return flow.

## Selected boundary

- Refresh the repository README, documentation index, onboarding and intake
  contract so Frontier Software Factory and the RP route are primary.
- Add a canonical `docs/wiki/` reader journey with overview, setup, handover,
  data contracts, engineering verification and troubleshooting pages.
- Explain the exact Envisioning outcome set and receiver record layout with
  synthetic Caldova examples.
- Preserve legacy 1.x and Work IQ material as compatibility or acquisition
  routes, not the headline product story.
- Prepare native GitHub Wiki source content only; publication remains a
  separate maintainer action.

## Non-goals

- No new receiver behavior, schema, workflow or GitHub automation.
- No repository bootstrap ZIP, tenant provisioning, application deployment or
  live Factory orchestration.
- No native GitHub Wiki publication, repository-settings change or release.
- No real customer, engagement, person or protected artifact content.

## Approval gate

The maintainer approved the design on 14 December 2026 in
[issue comment 7687362314](https://github.com/urruegg/frontier-software-factory/issues/4#issuecomment-7687362314).
The maintainer approved the linked implementation plan and selected
subagent-driven execution on 14 December 2026. Issue creation and these
decisions do not establish readiness labels, native Wiki publication or
release approval.
