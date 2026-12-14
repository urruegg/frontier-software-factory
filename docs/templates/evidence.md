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

## Requirements Package receiver result

Use for the exact M1
[Requirements Package handover](../intake/README.md#requirements-package-receiver-m1).
Keep this receipt outside the producer output and record supplied files; do not
rewrite their bytes to make a result pass.

- Producer revision/export identity: <full producer revision and sanitized export reference>
- RP identity and revision: <`RP-YYYY-nnn` and `rN`>
- Producer/receiver map result: <confirmed exact-byte copies or named gap>
  - `requirements-package.json` → `package.json`
  - `requirements-package.md` → `package.md`
  - caller-named external receipt → `receipt.json`
  - each inventoried attachment → the same path below `attachments/`
- Receiver revision: <full commit actually used for validation>
- Validation command: <exact `python -m tools.intake requirements-package ... --base-ref ...` command>
- `--base-ref`: <exact protected-branch commit or ref and why it was authoritative>
- Exit/result: <exit code, canonical coverage result, or fixed failure category>
- RP failure category, if any: <`RP_SCHEMA`, `RP_PROJECTION`, `RP_RECEIPT`, `RP_INVENTORY`, `RP_ATTACHMENT`, `RP_REFERENCE`, `RP_SUPERSESSION`, `RP_SIGNOFF`, `RP_IMMUTABLE` or `RP_COVERAGE`; Not applicable on a passing result>
- Capability Baseline compatibility command, if attempted: <exact command or Not performed>
- CB failure category, if any: <`CB_SCHEMA`, `CB_REFERENCE`, `CB_CASE_COLLISION` or `CB_EVIDENCE`; Not applicable on a passing validation-only result>
- Immutable revision outcome: <new `rN` is beside prior revisions and no merged revision changed, moved or was deleted, or named gap>
- External receipt evidence reference: <sanitized reference to evidence proving the exact external receipt>

Passing technical validation does not prove human Triage, Gate Spec approval,
Capability Baseline acceptance, issue/PR creation, approval, merge, repository
setting changes, host discovery, live tenant access or release/deployment.
Record each of those actions as `Not performed` unless there is separate,
authoritative human or host evidence:

| Human, repository or host action | Status | Separate evidence/reference |
|---|---|---|
| Triage disposition or baseline acceptance | Not performed | <reference or reason> |
| Gate Spec decision | Not performed | <reference or reason> |
| Issue/PR creation, approval, merge or closure | Not performed | <reference or reason> |
| Protected-branch, metadata or repository-setting action | Not performed | <reference or reason> |
| Copilot host discovery or live service/tenant check | Not performed | <reference or reason> |
| Tag, release or deployment | Not performed | <reference or reason> |

<a id="frontier-compatibility-receipt"></a>

## Legacy Frontier 1.x compatibility receipt

Use only for a
[legacy Frontier 1.x starter handoff](../intake/README.md#legacy-frontier-1x-starter-compatibility).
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
