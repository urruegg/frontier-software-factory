# M1 compatible Requirements Package receiver design

| Field | Value |
|---|---|
| Version | 0.1 |
| Date | 2026-12-13 |
| Status | Approved by the maintainer on 2026-12-13; plan approval pending |
| Issue | [Factory #2](https://github.com/urruegg/frontier-software-factory/issues/2) |
| Idea | [M1 receiver intake](../ideas/2026-12-13-m1-compatible-receiver.md) |
| Plan | [M1 receiver implementation plan](../plans/2026-12-13-m1-compatible-receiver-plan.md) |
| Sprint | [SPRINT-001](../sprints/SPRINT-001-m1-compatible-receiver.md) |
| Companion | [Frontier Envisioning #131](https://github.com/urruegg/frontier-envisioning/issues/131) |
| Authority | [Factory working agreement](../../AGENTS.md) |

## Intent

Make `urruegg/frontier-software-factory` a compatible receiver for one
published Frontier Envisioning 2.0.0 Requirements Package revision. Keep the
first slice testable and bounded: prove the hand-over contract before adding
Triage, gates, dispatch, releases, Capability Baseline events or the remaining
SDLC control plane.

The receiver must preserve the package bytes and its revision history. Markdown
is a reading projection; the canonical JSON and the external receipt are the
machine authorities used by checks.

## Goals

- Receive the exact 2.0.0 RP, naming-profile and baseline contracts through a
  documented schema lock.
- Store each revision as ordinary committed documents in
  `docs/intake/records/RP-.../rN/`; never use a ZIP as intake input.
- Fail closed on projection, receipt, inventory, reference, supersession,
  coverage or immutability errors.
- Preserve the legacy 1.0 intake as read-only history.
- Pin repository custom agents and delegated coding work to MAI Code 2 with an
  offline consistency check.
- Leave the repository ready for human release preparation, not release itself.

## Non-goals

- Triage-to-issue creation, Gate Spec, Gate Go-Live, dispatch, release
  automation, Capability Baseline emission and Tech Stack materialisation.
- Repository bootstrap, customer application code, tenant access or deployment.
- Adopting HVE Core or another engineering method.
- Claiming that repository files enforce model availability, user Chat
  selection or host policy outside supported custom-agent profiles.

## Anti-goals

- Repairing an invalid package instead of rejecting it.
- Treating business sign-off as Gate Spec or implementation permission.
- Replacing immutable merged revisions.
- Executing HTML attachments or importing arbitrary archives.
- Describing a tag, release, issue state or live host setting as complete
  because a document says it should exist.

## Verified starting point

- Frontier Envisioning `v2.0.0` is a published non-draft release.
- The factory repository has no release and [PR #1](https://github.com/urruegg/frontier-software-factory/pull/1)
  is open, not declined.
- The factory issue set was empty before [#2](https://github.com/urruegg/frontier-software-factory/issues/2).
- The current factory intake validates only schema 1.0 and cannot receive a
  Requirements Package.
- The current factory custom-agent profiles do not select a model.
- RP identity fields retain authored spelling, including `RP-YYYY-nnn`.
  Capability Baseline identity fields use lowercase tokens, and the plugin
  binds package and baseline references case-insensitively.

## Approaches

| Approach | Benefit | Trade-off | Decision |
|---|---|---|---|
| Implement the full M1-M3 programme | One large target design | Too much scope before the first real RP crosses the seam; mixes human release work with code | Reject now |
| M1 compatible-receiver slice | Proves schema, intake and revision integrity with reviewable tests | Leaves Triage, gates and baseline emission for later packages | **Selected** |
| Governance and model pin only | Fastest | Does not make the factory a receiver and leaves the stated outcome untested | Reject |

## Selected design

### 1. Record decisions and terminology

Add one ADR for each approved decision family in the supplied package, but do
not copy its internal evidence. At minimum record:

- Subsystem as a path/profile boundary in the mono-repo;
- RP revisions as committed documents, never a ZIP;
- Superpowers as the only engineering method;
- standard rules under `sdlc/rules/`;
- customer-owned repository naming;
- HTML as opaque mockup data;
- plugin-owned schemas vendored by the template;
- customer-selected release and governance actions.

User-visible standard text changes to **Frontier Software Factory**. Historical
provenance and licence evidence remain immutable. Terminology exemptions must be
narrow and testable.

### 2. Vendor contracts from the published plugin

Copy the three 2.0.0 contracts into `docs/intake/schemas/`:

- `frontier-requirements-package/1.0`;
- `frontier-naming-profile/1.0`;
- `frontier-capability-baseline/1.0`.

`schemas.lock.json` records the plugin tag, source path and SHA-256 for each
file. A check fails if a vendored file changes without a lock update. Schema
updates require a separate reviewed sync change naming the exact plugin tag.

The M1 receiver does not own or fork the contracts.

The exact source bindings are:

| Contract | `v2.0.0` source |
|---|---|
| Requirements Package | `plugin/skills/frontier-software-factory/references/requirements-package.schema.json` |
| Naming profile | `plugin/skills/frontier-agent-identity/kit/config/naming-profile.schema.json` |
| Capability Baseline | `plugin/skills/frontier-software-factory/references/capability-baseline.schema.json` |

The published 2.0.0 release has no separate external-receipt schema. M1 therefore
validates the exact `frontier-requirements-export-receipt/1.0` wire shape emitted
by `export_requirements.py` at `v2.0.0`, locks a golden receipt fixture and
compares each receipt output entry with the copied bytes. A future plugin receipt
schema replaces this derived validator only through a reviewed schema sync.

`schemas.lock.json` is canonical UTF-8 JSON with one `source_tag` field and a
stable sorted `schemas` array. Each row contains `schema`, `source_path` and the
lowercase SHA-256 digest.

### 3. Add a Requirements Package intake route

Keep the existing 1.0 route read-only. Add an explicit RP route that:

1. validates canonical package JSON against the vendored schema;
2. regenerates the Markdown projection and compares bytes;
3. verifies the external receipt and every inventory hash;
4. resolves package references and qualified identities;
5. rejects a Domain or hand-over-scope change on an existing RP identity;
6. requires exactly one `PRIMARY` Work Package for every in-scope acceptance
   criterion;
7. rejects edits to an already merged revision folder;
8. allows a later revision beside the previous revision;
9. refuses ZIP, unsafe path, unsupported file or inherited sign-off inputs;
10. produces a deterministic AC coverage report with `Met`, `Gap` and
    `Not assessed` categories.

The receiver uses the package's authored Work Package IDs and preserves its
revision metadata. It does not create GitHub issues during M1.

#### Intake interface

The incoming record layout is:

```text
docs/intake/records/RP-YYYY-nnn/rN/
  package.json
  package.md
  receipt.json
  attachments/
```

Attachment paths below `attachments/` match the package inventory paths. The
external receipt is copied into `receipt.json` without transformation.

The content-validation command is:

```text
python -m tools.intake requirements-package docs/intake/records/RP-YYYY-nnn/rN --base-ref <commit-or-ref>
```

The command prints canonical UTF-8 JSON containing `rp_id`, `revision`,
`coverage`, `result` and `category`. `coverage` follows canonical acceptance
order and has one row per criterion with `acceptance`, `category` and
`primary_references`. Coverage categories are `Met`, `Gap` and `Not assessed`.
`Not assessed` is reserved for an explicitly excluded acceptance record.
Exactly one in-scope `PRIMARY` is `Met`; zero or multiple are `Gap`. A coverage
gap emits the report and exits nonzero with category `RP_COVERAGE`.

Failure categories are fixed as `RP_SCHEMA`, `RP_PROJECTION`, `RP_RECEIPT`,
`RP_INVENTORY`, `RP_REFERENCE`, `RP_SUPERSESSION`, `RP_COVERAGE`,
`RP_IMMUTABLE`, `RP_ATTACHMENT` and `RP_SIGNOFF`. Other-stage failures use the
applicable category with a machine-readable detail. The command emits no
success-shaped result when invalid.

`--base-ref` is mandatory. The protected-branch tree at that ref is the
authoritative set of prior committed records. The command loads all base-tree
`package.json` files, adds the incoming working-tree revision and rejects a
changed or deleted path below an existing base-tree
`docs/intake/records/<rp>/rN/` directory. A new, unmerged revision is the only
editable candidate. Initial receiver tests use an isolated temporary Git
repository so shallow-clone, base-tree, added-revision and changed-history
behaviour is exercised without relying on the developer's current checkout.

#### Reference and sign-off semantics

The package set is the incoming working-tree revision plus every
`package.json` from the `--base-ref` tree under `docs/intake/records/`.
Unqualified references resolve globally across that set and must match exactly
once. Qualified references use the exact RP identity and revision and fail when
the referenced record is not in the set.

A valid `business_signoff` is accepted when its RP identity, revision, scope and
inventory digest match the incoming package. It remains only consistency
evidence and does not satisfy a gate. A sign-off copied unchanged from a prior
revision is therefore rejected by exact revision or inventory binding.

### 4. Treat attachments as untrusted data

HTML is accepted only when inventoried as `mockup`. The receiver repeats the
plugin restrictions for UTF-8, maximum size and forbidden active elements.
Checks read bytes for hash and structure validation but never render or execute
them. HTML and JSON are bounded to 1 MiB; other ordinary attachments are bounded
to 16 MiB each. Accepted suffixes are `.md`, `.txt`, `.json`, `.pdf`, `.docx`,
`.xlsx`, `.pptx`, `.csv` and the specially restricted `.html` mockup type.
All archives and other suffixes fail explicitly.

### 5. Share fixtures, not copied validators

Add Caldova fixtures for:

- a valid RP revision 1;
- a valid later revision;
- valid baseline data;
- bad projection, receipt, inventory or reference data;
- duplicate or missing PRIMARY coverage;
- same-RP scope changes;
- inherited sign-off;
- edited immutable revision;
- ZIP input;
- unsafe or active HTML;
- completed baseline without required evidence.

The plugin remains the source of truth. The factory tests compare result
categories and the fixture outcomes; it does not duplicate the plugin's product
implementation.

M1 validates Capability Baseline schema shape and package binding as
compatibility fixtures only:

```text
python -m tools.intake capability-baseline <baseline.json> --package <record>/package.json
```

The command compares the lowercase baseline token fields with the authored RP,
Subsystem and Work Package IDs by case-insensitive exact match. It rejects a
missing RP revision, a Subsystem or Work Package outside that package and a
completed record without evidence. It returns `CB_SCHEMA`, `CB_REFERENCE`,
`CB_CASE_COLLISION` or `CB_EVIDENCE` and does not accept, persist, project or emit
Capability Baseline records.

### 6. Pin MAI Code 2

Every `.github/agents/*.agent.md` profile receives:

```yaml
model: mai-code-2
```

`AGENTS.md` and `.github/copilot-instructions.md` require MAI Code 2 for
repository custom agents and delegated coding work unless the user explicitly
changes that selection for a task. This does not claim that the repository can
force Copilot Chat, an unavailable model, enterprise policy or non-custom-agent
host defaults.

An offline repository test parses all custom-agent frontmatter and fails if a
profile omits or changes the pin.

### 7. Correct current plugin status separately

[Frontier Envisioning #131](https://github.com/urruegg/frontier-envisioning/issues/131)
owns:

- the same MAI Code 2 profile and delegated-work pin in the plugin repository;
- directly related current-document corrections that identify 2.0.0 as
  published;
- explicit wording that the factory receiver remains unreleased and unvalidated
  until separate evidence exists.

Historical release records stay unchanged.

## Human-only boundary

This package may prepare `RELEASING.md`, compatibility text and closing-comment
drafts. Those preparation artefacts are part of the M1 documentation result;
creating the release itself remains a separate action. This package does not:

- close PR #1;
- change the repository description or settings;
- create or move `v0.2.0`;
- publish a release;
- merge, approve or apply protected labels;
- declare receiver validation complete.

Those actions require separate explicit maintainer execution and evidence.

## Verification

Focused tests must fail before the matching implementation.

Required final checks:

```text
python -m tools.dev check
python tools/dev.py check
```

The first command runs in the factory; the second runs in Frontier Envisioning.
The factory check must prove schema lock integrity, RP intake cases, model pin
coverage and documentation consistency. The plugin check must prove its
model/configuration test and all existing gates still pass. Pull requests must
paste the exact gate summaries and separately list unexecuted human actions.

## Approval request

The maintainer approved this design on 13 December 2026. That selection covers
the M1 compatible-receiver scope and the MAI Code 2 custom-agent/instruction
pin. It does not approve the implementation plan, implementation, a release or
any human-only action.
