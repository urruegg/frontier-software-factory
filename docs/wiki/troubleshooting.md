# Troubleshoot M1 diagnostics

- **Version:** 1.0
- **Date:** 2026-12-14
- **Author:** Frontier Software Factory maintainers
- **Status:** Current M1 recovery guide
- **Scope:** Every implemented RP and CB diagnostic category
- **References:** [Wiki home](README.md), [Intake contract](../intake/README.md), [Handover](handover.md), [Contracts](contracts.md), [Receiver evidence template](../templates/evidence.md)

[Wiki home](README.md) · [Contracts](contracts.md) · [Engineering](engineering.md)

## Recovery rule

Read the fixed diagnostic and return to the supplying evidence. Preserve the
failed command, selected base ref and sanitised result. Repair an unmerged
candidate or ask the producer for a corrected, separately reviewed package;
never change merged history merely to make a check pass, and never relabel a
failure as acceptance.

| Category | Evidence to inspect | Allowed repair | Stop or escalate |
|---|---|---|---|
| `RP_SCHEMA` | `package.json`, locked v2.0.0 schema location and schema error path | Obtain a producer-corrected package and recopy every affected output with unchanged bytes | Stop if the producer cannot resolve an authoritative schema decision; do not loosen the locked schema |
| `RP_PROJECTION` | Canonical `package.json`, `package.md` and naming profile | Return to the producer and replace the entire candidate projection from the corrected canonical package | Stop rather than hand-edit, reformat or independently regenerate producer output |
| `RP_RECEIPT` | `receipt.json`, package revision, output paths, statuses and manifest digest | Obtain a corrected producer receipt and recopy the exact producer files in the unmerged candidate | Stop on evidence that the receipt was generated for different bytes or a different export |
| `RP_INVENTORY` | Package/receipt inventory rows, local bytes, sizes, modes and SHA-256 values | Restore the exact producer-selected bytes and inventory metadata at the mapped receiver paths | Stop if exact original bytes cannot be established; do not normalise content or invent hashes |
| `RP_ATTACHMENT` | Attachment path, inventory role, suffix, content mode, safety result and symlink/junction status | In a producer-reviewed revision, use a safe ordinary attachment and retain the declared relative path | Stop for an archive, unsafe path, active HTML or unreadable/passive-safety ambiguity; M1 never extracts or executes it |
| `RP_REFERENCE` | Record path, RP identity/revision, `--base-ref`, source and version references, plus base-ref Git result | Correct the unmerged candidate mapping or select the intended authoritative base ref and rerun; ask the producer to repair invalid references | Stop on inaccessible or ambiguous source authority, or if the requested correction would alter merged history |
| `RP_SUPERSESSION` | Prior/base-tree revisions and incoming history, including duplicate identities and supersession links | Supply a valid later revision and valid source history beside prior records | Stop if history is incomplete or revision identity is ambiguous; do not merge, delete or renumber prior revisions |
| `RP_COVERAGE` | Coverage report rows and each Work Package `PRIMARY` edge for selected acceptance criteria | Have the producer correct the reviewed coverage so every selected criterion has exactly one PRIMARY | Stop if accountability or exclusion remains undecided; human wording cannot be added merely to force `Met` |
| `RP_SIGNOFF` | Sign-off binding, material inventory digest and ordered readiness digest, if present | Obtain corrected sign-off material from the producer and replace the unmerged candidate consistently | Stop if the signed/reviewed facts cannot be identified; sign-off does not permit implementation or prove reviewer authentication |
| `RP_IMMUTABLE` | Authoritative base-tree version of the incoming identity/revision and byte comparison | Create a new eligible revision with producer authority; leave the existing merged revision unchanged | Stop and escalate any request to edit, replace, move or extend an existing merged `rN` path |
| `CB_SCHEMA` | Baseline and package schema error paths and any archive/ordinary-file issue | Correct the supplied fixture against the locked schema and retry as validation-only input | Stop if schema intent is unresolved; do not weaken the schema or treat validation as persistence |
| `CB_REFERENCE` | Baseline RP binding, Subsystem and Work Package source/source-version pairs | Correct the fixture to reference the selected package revision exactly | Stop if the engineering identity cannot be determined from accepted evidence; do not guess a target |
| `CB_CASE_COLLISION` | Duplicate case-folded Subsystem or Work Package IDs in package input | Remove or rename the ambiguous authored identity in the producer-owned package revision | Stop rather than choose by display case; no validation run resolves which colliding identity was intended |
| `CB_EVIDENCE` | Completed baseline records and their evidence arrays | Add evidence to the supplied fixture where the completed state is supported, then retry | Stop if completion is not evidenced; a completed status must not be downgraded merely to make validation pass |

## Rerun and record

After a permitted repair, run the same focused validation with the selected
evidence and record the complete result. A valid result permits only the claim
made by that command. It does not perform human Triage, accept an engineering
baseline, create work, emit a Capability Baseline, publish a native Wiki or
authorise implementation, host access or release.
