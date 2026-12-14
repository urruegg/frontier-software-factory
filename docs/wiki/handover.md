# Hand over an Envisioning Requirements Package

- **Version:** 1.0
- **Date:** 2026-12-14
- **Author:** Frontier Software Factory maintainers
- **Status:** Current M1 procedure
- **Scope:** Exact byte-preserving RP copy, validation, coverage, and human Triage boundary
- **References:** [Wiki home](README.md), [Setup](setup.md), [Intake contract](../intake/README.md), [Evidence template](../templates/evidence.md), [ADR-0001](../adr/0001-m1-receiver-decisions.md)

[Wiki home](README.md) · [Overview](overview.md) · [Setup](setup.md)

## Example: Caldova Industrial AG

Assume Envisioning has produced reviewed package `RP-2026-042`, revision `r1`,
for Caldova Industrial AG. The producer selects ordinary files from a fresh
export destination:

```text
<caller-selected-parent>/
  <fresh-export-destination>/
    requirements-package.json
    requirements-package.md
    attachments/
      operating-context.md
  caldova-export-receipt.json
```

`requirements-package.json` is canonical JSON, while
`requirements-package.md` is its deterministic reading projection. The
external receipt proves the exported output set. The receipt remains outside
the producer output directory and may have any caller-selected filename.
Inventoried attachments retain their reviewed bytes, relative paths and roles.
The package naming profile constrains terminology.

Do not repair, reserialise, normalise line endings, regenerate projections,
rename attachment paths or otherwise transform these files. ZIP, TAR, 7z and
other archives are not accepted intake inputs.

## Outcome files and copy map

Create a new intake revision in a branch:

```text
docs/intake/records/RP-2026-042/r1/
  package.json
  package.md
  receipt.json
  attachments/
    operating-context.md
```

Copy the producer output using exactly this receiver map:

| Producer file | Factory receiver file | Copy rule |
|---|---|---|
| `requirements-package.json` | `package.json` | Exact bytes |
| `requirements-package.md` | `package.md` | Exact bytes |
| Producer's caller-named external receipt | `receipt.json` | Exact bytes |
| Each inventoried attachment | Same relative path below `attachments/` | Exact bytes |

Receiver filenames are normalised for layout; file content is not rewritten.
For every row, compare the producer and receiver hashes or byte-for-byte
content and confirm equality. A changed result is evidence of a transformation
and must not be presented as an unchanged M1 handover.

For example, a successful SHA-256 comparison for every copied row is positive:

| Copy | Factory receiver file | Producer hash | Receiver hash | Result |
|---|---|---|---|---|
| JSON | `package.json` | `0f3b7a3c6adf1d2e9c84b5a7601e2d3f4a5b6c7d8e9f0123456789abcdef0123` | `0f3b7a3c6adf1d2e9c84b5a7601e2d3f4a5b6c7d8e9f0123456789abcdef0123` | Equal |
| Markdown | `package.md` | `9a8b7c6d5e4f3210fedcba9876543210abcdeffedcba98765432100123456789` | `9a8b7c6d5e4f3210fedcba9876543210abcdeffedcba98765432100123456789` | Equal |
| Receipt | `receipt.json` | `4e5f60718293a4b5c6d7e8f90123456789abcdef0123456789abcdef01234567` | `4e5f60718293a4b5c6d7e8f90123456789abcdef0123456789abcdef01234567` | Equal |
| Attachment | `attachments/operating-context.md` | `b1c2d3e4f5061728394a5b6c7d8e9f00123456789abcdef0123456789abcdef0` | `b1c2d3e4f5061728394a5b6c7d8e9f00123456789abcdef0123456789abcdef0` | Equal |

These are positive examples, not recorded hashes for a particular handover.

HTML is admitted only when inventoried as passive `mockup` data. It is never
rendered or executed by the intake tooling.

## New revision beside existing history

If `RP-2026-042/r1` has already merged, a later delivery is a separate path:

```text
docs/intake/records/RP-2026-042/r1/
docs/intake/records/RP-2026-042/r2/
```

Merged revisions are immutable. Never edit, delete, move or extend an existing
`rN` directory. The only editable candidate is a new, unmerged revision on the
intake branch.

## Create and validate the intake PR

Commit only the reviewed, unchanged revision and open an intake pull request
under the repository's normal process. The M1 command does not create the
branch or PR. From the repository root run:

```text
python -m tools.intake requirements-package docs/intake/records/RP-2026-042/r1 --base-ref <commit-or-ref>
```

`--base-ref` is mandatory. It must identify the protected-branch commit or ref
whose tree is authoritative for previous RP records and immutable history.
Do not replace it with the current working tree. The selected base ref must be
recorded with the exact command and result.

The receiver validates the locked v2.0.0 schema, exact Markdown projection,
external receipt, byte inventories, attachment safety, references,
supersession, exactly one in-scope `PRIMARY`, sign-off binding and immutable
base-tree revisions. It does not contact a producer or tenant and does not
unpack an archive.

## Read the coverage report

Success returns a canonical acceptance-coverage report. Review it as evidence
that the supplied revision met the technical receiver contract, including
coverage of the inventoried outcome set. Record the complete command, chosen
base ref, result, and any sanitised evidence in the
[receiver evidence template](../templates/evidence.md#requirements-package-receiver-result).

Failure stops receipt and returns a fixed category:

`RP_SCHEMA`, `RP_PROJECTION`, `RP_RECEIPT`, `RP_INVENTORY`,
`RP_ATTACHMENT`, `RP_REFERENCE`, `RP_SUPERSESSION`, `RP_SIGNOFF`,
`RP_IMMUTABLE` or `RP_COVERAGE`.

Correct the producer input, selected mapping or evidence in a new eligible
revision or unmerged candidate as appropriate. Never convert a failed result
into a successful handover, and never mutate merged history to make validation
pass. A passing offline report still does not prove human approval, authentic
source retrieval, merge, release or live host behaviour.

## Human Triage

The intake PR now carries the unchanged files, exact command and coverage
report. Human Triage is a separate decision. A human reviewer decides:

- disposition and whether the handover may proceed;
- whether the package is the accepted baseline for later engineering work;
- which clarifications or blockers remain;
- whether to create an approved specification, test-first implementation plan
  and later Work Package items.

Technical validation supplies evidence; it does not perform or replace that
decision. Business sign-off in the RP is not Gate Spec, and a package hash or
passing receiver result is not implementation, merge or release permission.

## Later Capability Baseline compatibility

If a Capability Baseline fixture is supplied later, M1 can validate it against
the accepted package:

```text
python -m tools.intake capability-baseline <baseline.json> --package <record>/package.json
```

This is validation only. A success or a `CB_SCHEMA`, `CB_REFERENCE`,
`CB_CASE_COLLISION` or `CB_EVIDENCE` result does not create, persist, project or
emit a Capability Baseline. It does not accept an engineering baseline or
authorise implementation.

An independently produced Capability Baseline may return to Envisioning only
through later separately governed engineering and evidence work. M1 implements
no such production or return action.

## Responsibility summary

| Stage | M1 establishes | Separate authority |
|---|---|---|
| Technical receiver validation | Offline byte, schema, projection, receipt, inventory, reference, coverage, sign-off and immutability result | The person who reviews and records evidence |
| Human Triage | Validated input and coverage | Human disposition and baseline-acceptance decision |
| Engineering | None beyond supplied package evidence | Approved specification, test-first plan, implementation, review and tests |
| Capability Baseline | Validation-only compatibility result when a fixture is supplied | Independent later production, persistence and return evidence |
| Repository and release | `--base-ref` immutability comparison | Controls, issue/PR actions, labels, approval, merge, closure and release |

The canonical byte contract remains the
[intake Requirements Package receiver](../intake/README.md#requirements-package-receiver-m1).
Repository pages in `docs/wiki/` are the canonical wiki source, not a published
native Wiki; native publication requires exact-commit and separate maintainer
evidence.

Next: [Understand the RP and CB contracts](contracts.md)
