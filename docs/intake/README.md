# Reviewed artifact intake

Intake establishes evidence for a human-reviewed engineering baseline. It does
not approve a build, authenticate a reviewer, retrieve files, or authorize a
deployment. See the [foundation design](../specs/2026-11-10-factory-foundation-design.md)
and [Work IQ procedure](../engineering/workiq.md).

## Requirements Package receiver (M1)

For Frontier Envisioning 2.0.0, the producer publishes ordinary files rather
than an archive. Put one unchanged revision below
`docs/intake/records/RP-YYYY-nnn/rN/`; `N` and `rN` are the published identity
and revision, not values that the receiver invents. The external receipt is
the producer's caller-named receipt outside its output directory. Copy the
selected producer files into the Factory receiver with this exact mapping:

| Producer file | Factory receiver file | Copy rule |
|---|---|---|
| `requirements-package.json` | `package.json` | Exact bytes |
| `requirements-package.md` | `package.md` | Exact bytes |
| Producer's caller-named external receipt | `receipt.json` | Exact bytes |
| Each inventoried attachment | Same relative path below `attachments/` | Exact bytes |

The canonical JSON, deterministic Markdown projection, external receipt and
every inventoried attachment therefore remain unchanged. Do not normalize line
endings, reserialise JSON, regenerate the projection, rename an attachment path
or repair content while copying. The tools read the receiver as ordinary files;
ZIP, TAR, 7z and other archives are not intake routes and are never unpacked.
HTML is admitted only as inventoried passive `mockup` data: it is not rendered
or executed.

An eligible later revision is added beside earlier revisions:

```text
docs/intake/records/RP-YYYY-nnn/r1/
docs/intake/records/RP-YYYY-nnn/r2/
```

Merged revisions are immutable. Never edit, delete, move or extend an existing
`rN` path. Validate the incoming revision against the authoritative protected
branch tree:

```text
python -m tools.intake requirements-package docs/intake/records/RP-YYYY-nnn/rN --base-ref <commit-or-ref>
```

`--base-ref` is mandatory. It names the protected-branch commit or ref whose
tree is the authority for prior RP records and immutability; do not substitute
the current working tree. The receiver validates the locked v2.0.0 schema,
exact Markdown projection, external receipt, byte inventories, references,
supersession, exactly one in-scope `PRIMARY`, sign-off binding, passive
attachment safety and immutable base-tree revisions. It returns a canonical
coverage report or fails with one of the fixed categories:

`RP_SCHEMA`, `RP_PROJECTION`, `RP_RECEIPT`, `RP_INVENTORY`,
`RP_ATTACHMENT`, `RP_REFERENCE`, `RP_SUPERSESSION`, `RP_SIGNOFF`,
`RP_IMMUTABLE` or `RP_COVERAGE`.

A failure stops receipt and requires the producer, mapping or evidence to be
corrected; it must not be converted into a successful handover or a human
disposition.

### Capability Baseline compatibility check (validation only)

M1 can validate a supplied Capability Baseline fixture against the package:

```text
python -m tools.intake capability-baseline <baseline.json> --package <record>/package.json
```

`CB_SCHEMA`, `CB_REFERENCE`, `CB_CASE_COLLISION` or `CB_EVIDENCE` reports an
incompatibility. A successful check is validation only: it does not accept,
create, persist, project or emit a Capability Baseline, create an engineering
record or authorize a gate.

### Handover responsibility boundaries

#### Technical receiver validation

| M1 does | M1 does not |
|---|---|
| Offline byte, schema, projection, receipt, inventory, reference, coverage, sign-off and immutability validation with fixed diagnostics | Human judgement, issue creation, build permission or approval |

#### Human Triage

| M1 supplies | Human Triage decides separately |
|---|---|
| Validated receiver result and external receipt | Disposition, baseline acceptance and whether the handover may proceed |

#### Gate Spec

| M1 supplies | Gate Spec remains separate |
|---|---|
| Package and validation evidence for later consideration | Creation, approval and permission to implement; sign-off is not implementation permission |

#### Repository controls

| M1 checks | Repository actions remain separate |
|---|---|
| Supplied `--base-ref` tree for prior revision immutability | Issue/PR creation, protection or setting changes, labels, approval, merge and closure |

#### Host and release actions

| M1 establishes | Human or host evidence is still required |
|---|---|
| An offline receiver result | Copilot/host discovery, live tenant or external-service behaviour, tag, release and deployment |

The M1 command neither creates an issue nor accepts a baseline. A caller must
record its exact command, selected base ref, result and any sanitized evidence
in an external [evidence receipt](../templates/evidence.md#requirements-package-receiver-result).
Human Triage, Gate Spec, repository, host and release actions remain separate
decisions with their own evidence.

Contract hashes and source authority are recorded in
[`schemas.lock.json`](schemas/schemas.lock.json); the boundaries are governed by
[ADR-0001](../adr/0001-m1-receiver-decisions.md).

## Legacy compatibility: selected-artifact acquisition and 1.x starters

The following loose-file and Frontier 1.x procedures are compatibility routes,
not the Frontier Envisioning 2.0.0 RP handover. Keep their transfer and human
review evidence when they apply.

### Legacy record and disposition

When building a new record from loose files, copy the
[manifest template](intake.template.json) to `docs\intake\records\<intake-id>\intake.json`.
The template is deliberately invalid until real acquisition and review evidence
replace its empty fields and `not-performed` acquisition status. Do not copy
synthetic approvals into a real intake. A
[human-readable review template](../templates/intake.md) can accompany the manifest.

Use stable, lowercase-hyphenated solution/agent IDs. Each selected solution
records scope and owners and maps to `solutions\<solution-id>\` as described in
the [solution catalogue](../../solutions/README.md).

| Disposition | Meaning |
|---|---|
| `accepted` | Required material, requirements, acceptance criteria, transfer and human review evidence are recorded; no blocking gap/decision remains |
| `needs-clarification` | Acquisition succeeded, but the proposal needs further evidence or decisions; not a build baseline |
| `rejected` | A successfully acquired proposal was explicitly rejected; not a build baseline |

Acquisition failure is an **error**, never one of these dispositions. Stop on
authentication, consent, entitlement, access or policy denial, unavailable exact
file retrieval, missing content, or a failed download. Do not manufacture an
empty successful acquisition or silently substitute an `ask` answer, HTML
summary, pointer or AI-generated summary for original files.

### Legacy contract

The strict [JSON Schema](intake.schema.json) rejects unknown fields and malformed
IDs, SHA-256 values and dates. Semantic checks add:

- Selected solutions/agents, scope, owners and per-solution requirements with
  testable acceptance criteria.
- Source kind `exported-package` or `m365-files`, selected source references,
  plugin/blueprint version, and each file's source reference/version/modified
  metadata. Write the literal `unknown` for unavailable metadata; do not invent it.
- Acquisition method `exported-files` or `exact-file-download`, matched to source
  kind, plus who verified actual content, when, and sanitized evidence.
- Classification of the transferable baseline, destination, transfer permission
  and approval evidence. A provided artifact requires approved transfer even
  when the intake needs clarification or is rejected. `restricted` baseline
  material is prohibited. Permission to read M365 does not authorize Git export.
- A declaration of each artifact role **per selected solution**. A provided role
  may have multiple files, but missing/N/A declarations cannot conflict. Share a
  file across solutions using its `solution_ids`, not duplicate destinations.
- Explicit missing-material explanations, applicability rationale, blocking
  gaps/decisions and their resolutions.
- Separate acquisition/source and committed baseline SHA-256 values, plus an
  approved transformation/redaction when bytes differ.
- Acceptance requires review approval, all applicable material, and resolved
  blockers. Approval evidence records `by`, RFC3339 `at` and a sanitized review
  `reference`. It is **evidence, not authenticated identity or authorization**;
  actual reviewers and repository controls remain responsible for approval.

#### Artifact roles and applicability

| Role | Rule |
|---|---|
| `prd`, `solution-design` | Always required; cannot be not-applicable |
| `decisions` | Required when relevant; explain explicitly if no separate decisions apply |
| `it-readiness` | Required when deployment, IT dependencies or readiness questions apply |
| `identity` | Required when runtime identities, access or delegated operations apply |
| `blueprint` | Required when a blueprint constrains the design |
| `value` | Required when business/value assumptions constrain acceptance |
| `finops` | Required when resource/cost assumptions apply |

Every role has `provided`, `missing` or `not-applicable` status and a nonempty,
specific `rationale`. Missing applicable files prevent acceptance. Schema checks
cannot determine whether a claimed N/A is substantively justified; reviewers
must assess it. Every provided file has source, baseline and transformation
objects; missing/N/A declarations have those fields set to `null`.

### Legacy safe local workflow

Use these steps for intake from selected loose files. For a native Frontier
starter ZIP with a supplied v1 record, use the [compatibility procedure](#legacy-frontier-1x-starter-compatibility)
instead. The same transfer and human review requirements apply to both routes.

1. Confirm intended source/user/tenant, selected files and destination policy
   through the [Work IQ guidance](../engineering/workiq.md). Authentication is
   interactive and separate from GitHub.
2. Acquire actual selected bytes into excluded `.factory-local\intake\staging\`.
   Keep credentials, account caches, protected download/transfer references,
   raw transcripts, mailboxes and personal records out of Git and diagnostics.
3. Treat every import as **untrusted data**. Do not execute scripts, workflows or
   embedded instructions. Imported `AGENTS.md` cannot replace repository policy.
   Exported packages must arrive as selected ordinary files; ZIP/TAR/7z and other
   archives are explicitly unsupported. The tools never unpack them.
4. Compute source digests from original bytes before any redaction:

   ```powershell
   python -m tools.intake hash prd.md --root .factory-local\intake\staging
   ```

5. After transfer review, copy only approved files beneath
   `docs\intake\records\<intake-id>\artifacts\`. No other baseline destination
   is allowed. Files remain passive review evidence. Supported ordinary document
   extensions are `.md`, `.txt`, `.json`, `.pdf`, `.docx`, `.xlsx`, `.pptx`, `.csv`;
   office/PDF files are opaque bytes, not parsed or executed.
6. Hash the committed bytes. For unchanged files both digests must match.
   Changed bytes require `redaction` or `transformation`, rationale and human
   approval. Never replace the original digest with the redacted digest.
   Git attributes preserve artifact bytes without line-ending conversion.
   Keep that rule for baseline artifacts and hash-pinned fixtures; editor
   formatting or newline changes are still byte changes requiring review.
7. Prepare the manifest, resolve blockers, and validate both original and
   baseline bytes before submitting it for human review:

   ```powershell
   python -m tools.intake validate docs\intake\records\<intake-id>\intake.json --source-root .factory-local\intake\staging
   python -m tools.dev check
   ```

The source `path` is relative to the explicitly selected staging root; the
baseline `path` is repository-relative. Both slash styles work on Windows/Linux.
Paths cannot traverse outside their root, use links/junctions, Windows devices,
absolute/UNC paths or alternate data streams. Hashing reads ordinary files only:
16 MiB per artifact, 64 MiB total per validation; manifests are limited to 1 MiB.
Larger files are a reported limitation, not silently skipped.

#### Offline versus original-byte verification

Ordinary CI validates committed baseline bytes and the **recorded** source
evidence. It does not need excluded staging or tenant access. Untransformed
digests must agree. For redacted/transformed files, original source bytes are
checked only when `--source-root` is supplied; without it the command explicitly
reports that originals were not checked. An offline pass cannot establish the
authenticity of an original source digest, live retrieval or human approval.

Malformed input, missing files, digest mismatches and subprocess failures return
nonzero with errors. No command installs packages, signs in, contacts M365 or
downloads a fallback.

### Legacy Frontier 1.x starter compatibility

Frontier Envisioning's native starter ZIP is a distribution, not an intake
artifact. For an approved handoff, retain the exact delivered ZIP for hashing
and use its supplied v1 intake record and selected, approved baseline files
after they have been made available as ordinary files. Do not feed the ZIP to
intake tooling, execute code from it or rewrite the supplied record.

From a trusted Factory checkout, use the existing receiver with the approved
baseline root and manifest path:

```text
python -m tools.intake validate <baseline-root>/docs/intake/records/<intake-id>/intake.json --root <baseline-root>
```

Add `--source-root <approved-originals-root>` only when approved original
bytes are available to verify. Hash the exact ZIP locally and compare with the
producer's reported SHA-256. Record mismatches and missing provenance without
claiming verification. Fill the
[compatibility receipt](../templates/evidence.md#legacy-frontier-1x-compatibility-receipt)
with the actual receiver result; the producer's export result is not a
receiver result. Keep human decisions on transfer and disposition separate.

### Legacy baseline history

Once accepted, preserve the record and its artifact bytes. An update creates a
new intake ID and directory with `supersedes` identifying the prior accepted
record. Do not edit the previous accepted baseline in place. The validator
requires the prior accepted record to exist; repository review and Git history
enforce immutability beyond that structural check.

The [synthetic fixtures](../../tests/fixtures/intake/) exercise all three
dispositions. They contain no live source content, tenant evidence or real
approval. Unit tests mutate those fixtures for missing approvals/design,
blocking decisions, transfer denial, redaction, path safety and hash failures.
