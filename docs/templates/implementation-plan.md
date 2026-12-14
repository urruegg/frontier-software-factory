# Implementation plan: <topic>

- Status: proposed
- Approved specification: <reference>

## Scope and boundaries

State what the plan does and does not authorize.

## Tasks and dependencies

For each task, name the affected files, prerequisites, focused failing test,
implementation step and verification command. Keep independent work separate.

## Acceptance

Map each in-scope criterion from the accepted intake or approved specification to
a plan task and a planned check. For a Frontier handoff, cite the source document
and original requirement ID, and use the mapping in `handover/manifest.json`
when supplied. Flag missing sources or mappings rather than guessing. Use
`Not applicable` for work with no producer requirement.

| Producer requirement (document and ID) | Factory requirement and criterion (baseline or spec reference) | Plan task | Planned check |
|---|---|---|---|
| <source reference> | <requirement ID and exact criterion> | <task ID or heading> | <command or observation> |

Carry these rows into the [verification evidence](evidence.md#requirement-coverage).
List full validation and any user/admin-assisted live checks. Distinguish
offline evidence, actual service behavior and unverified assumptions.

## Review checkpoint

Obtain approval before architectural implementation. Release, merge, repository
settings and deployment require their own explicit authorization.
