# M1 compatible Requirements Package receiver

| Field | Value |
|---|---|
| Version | 0.1 |
| Date | 2026-12-13 |
| Status | Design approved 2026-12-13; implementation plan approval pending |
| Issue | [Factory #2](https://github.com/urruegg/frontier-software-factory/issues/2) |
| Design | [M1 compatible receiver design](../specs/2026-12-13-m1-compatible-receiver-design.md) |
| Plan | [M1 compatible receiver plan](../plans/2026-12-13-m1-compatible-receiver-plan.md) |
| Sprint | [SPRINT-001](../sprints/SPRINT-001-m1-compatible-receiver.md) |
| Plugin issue | [Frontier Envisioning #131](https://github.com/urruegg/frontier-envisioning/issues/131) |
| Owner | `@urruegg` |

## Problem and outcome

Frontier Envisioning 2.0.0 publishes a strict Requirements Package contract, but
this repository still implements the legacy 1.x intake. The first outcome is a
compatible receiver that accepts the published package unchanged and proves the
seam before any broader SDLC control-plane work starts.

The supplied hand-over document is review input, not an imported intake
artifact. Its selected facts are recorded without copying internal evidence or
customer material. Source SHA-256:
`B484BEE7A23662F07371EF0D4335D2D39FA2CF934285437BEE38BF9AB6CC3062`.

## Selected boundary

The next package is the M1 compatible-receiver slice:

- record the selected architectural decisions;
- rename current terminology;
- vendor the exact 2.0.0 schemas;
- add a Requirements Package intake route;
- validate revisions, inventory, projection, references and PRIMARY coverage;
- treat HTML mockups as opaque data;
- pin repository custom agents and delegated work to MAI Code 2;
- stop before human-only release, metadata, approval and closure actions.

The full M1-M3 control-plane programme remains future work.

## Non-goals

- No customer application, tenant access, deployment or production release.
- No ZIP-based hand-over or repository bootstrap.
- No HVE Core adoption.
- No automatic issue creation, release, tag, merge or repository-setting change.
- No claim that a static repository configuration globally locks every Copilot
  chat or host surface.

## Approval gate

The maintainer approved the design on 13 December 2026. Issue creation and that
approval do not establish plan approval or readiness. A person must approve the
linked test-first plan before code changes begin.
