# Verification evidence: <topic>

- Date: <YYYY-MM-DD>
- Tested revision/state: <reference>
- Platform and runtime versions: <observed values>

| Check | Result | Observable evidence |
|---|---|---|
| Offline foundation check | Not run | Reason |
| Negative-path tests | Not run | Reason |
| Skill discovery per host | Not run | Reason |
| Work IQ local CLI | Not run | Reason |
| Hosted MCP and selected artifact | Not run | Reason |
| GitHub server-side controls | Not run | Reason |

## Requirement coverage

Carry forward each in-scope criterion from the
[implementation plan](implementation-plan.md#acceptance). Cite the actual result
for this revision and criterion. Use `Met` only when observed evidence satisfies
the criterion, `Gap` when evidence shows a mismatch, and `Not assessed` with a
reason when evidence is missing or insufficient. A passing general check is
not a substitute for criterion-specific evidence.

| Producer requirement (document and ID) | Factory requirement and criterion (baseline or spec reference) | Plan task | Observed evidence | Assessment |
|---|---|---|---|---|
| <source reference> | <requirement ID and exact criterion> | <task ID or heading> | <result and evidence reference, or reason missing> | Not assessed |

## Frontier compatibility receipt

Use for a [native Frontier handoff](../intake/README.md#frontier-export-handoff).
Record the result outside the producer ZIP and intake manifest.

- Frontier Envisioning producer revision: <full commit and evidence reference>
- Factory receiver revision: <full commit actually used for validation>
- Export identity: <intake ID and SHA-256 of exact delivered ZIP bytes>
- Evidence kind: <synthetic compatibility or reviewed handoff>
- Receiver check: <exact command, exit code and observed result, or Not run with reason>
- Verification scope: <baseline only; originals not checked / baseline and original bytes / not run>

| Artifact role | Selected repository-relative baseline path |
|---|---|
| <role from the intake record> | <transfer-approved path> |

Do not claim verified compatibility without the recorded revisions, matching
export digest and a passing receiver result with a recorded command and scope.
Keep protected paths in an approved evidence location; share only a sanitized
reference. A receipt records technical evidence, not artifact transfer, intake
approval or live readiness.

## Review decisions

Record a human disposition and its reference separately from the evidence behind
the finding. Leave the disposition `Pending` until recorded by the decision-maker.

| Finding and evidence reference | Human disposition and reference | Next action |
|---|---|---|
| <finding reference> | Pending | <next action> |

## Outstanding actions

Identify the user, maintainer or administrator role needed, without credentials
or unnecessary personal details. Do not turn a blocked live check into a pass.

## Data handling

Confirm evidence excludes tokens, account caches, protected references and
sensitive source contents.
