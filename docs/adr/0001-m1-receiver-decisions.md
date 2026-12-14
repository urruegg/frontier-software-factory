# ADR-0001: M1 compatible receiver decisions

- Status: accepted
- Date: 2026-12-13
- Scope: factory
- Approval evidence: maintainer approval recorded in the [M1 receiver design](../specs/2026-12-13-m1-compatible-receiver-design.md)

## Context

The factory must receive the published Frontier Envisioning 2.0.0 Requirements
Package contract before the later SDLC control plane exists. The approved
[design](../specs/2026-12-13-m1-compatible-receiver-design.md),
[plan](../plans/2026-12-13-m1-compatible-receiver-plan.md) and
[sprint](../sprints/SPRINT-001-m1-compatible-receiver.md) constrain M1 to an
offline, reviewable compatibility seam. This record is customer-neutral; it
does not copy supplied customer evidence or approve release actions.

## Decision

- **D-1 — M1 boundary.** Implement the compatible receiver only: model policy,
  vendored contracts, RP validation, passive attachments and compatibility
  validation. Triage, gates, dispatch, releases, baseline emission and
  application materialisation are outside M1.
- **D-2 — Subsystem boundary.** Treat a Subsystem as a path/profile boundary
  within the mono-repository. Preserve authored RP identities and use the
  supplied naming profile; do not infer a new product architecture.
- **D-3 — Revision storage.** Store each RP revision as ordinary committed files
  under `docs/intake/records/RP-YYYY-nnn/rN/`, beside earlier revisions.
  Archives, including ZIP files, are not accepted intake inputs.
- **D-4 — Authorities.** Canonical `package.json` and the external
  `receipt.json` are machine authorities. Regenerate `package.md` only to
  compare it byte-for-byte; never repair supplied package content.
- **D-5 — Immutable history.** Require `--base-ref` for RP validation. The
  protected-branch Git tree at that ref is authoritative for prior records;
  existing revision paths cannot be changed, deleted, moved or extended, while
  one later unmerged revision is admissible.
- **D-6 — Plugin contracts.** Vendor the exact Frontier Envisioning `v2.0.0`
  Requirements Package, naming-profile and Capability Baseline schemas.
  `docs/intake/schemas/schemas.lock.json` records source paths, tag and
  SHA-256 values. The receiver does not fork the contracts.
- **D-7 — References, coverage and sign-off.** Resolve references against the
  base-tree package set plus the incoming revision, fail ambiguous or absent
  references, require exactly one in-scope `PRIMARY` per assessed acceptance
  criterion, and bind sign-off exactly to RP, revision, scope and inventory.
  Sign-off remains evidence, not Gate Spec or implementation permission.
- **D-8 — Opaque mockups.** Accept HTML only as inventoried `mockup` data after
  bounded passive-content checks. The receiver neither renders nor executes it.
- **D-9 — Baseline limitation.** `capability-baseline` validates only schema,
  package identity, revision and completion evidence. It does not accept,
  persist, project or emit Capability Baseline records.
- **D-10 — Engineering method and model.** Superpowers is the engineering
  method for this factory. Repository custom-agent profiles and delegated coding
  instructions use `mai-code-2`; no HVE Core method is adopted, and a repository
  file is not proof of host availability or chat-model selection.
- **D-11 — Ownership and human actions.** Standard rules belong under
  `sdlc/rules/` when that later scope is implemented, and a customer owns the
  generated repository naming. PR closure, metadata, approval, merge, tag and
  release actions remain explicit maintainer actions, never consequences
  inferred from implementation or offline checks.

The implemented RP commands are:

```text
python -m tools.intake requirements-package docs/intake/records/RP-YYYY-nnn/rN --base-ref <commit-or-ref>
python -m tools.intake capability-baseline <baseline.json> --package <record>/package.json
```

## Alternatives and rationale

Implementing M1-M3 together was rejected because it would mix the first
compatibility proof with unapproved governance and release behavior.
Governance-only changes were rejected because they cannot prove package
receipt. ZIP intake, repaired projections, mutable history and active HTML were
rejected because they weaken provenance and fail-closed handling. Adopting HVE
Core was rejected in favor of the existing Superpowers agreement.

## Consequences

The locked schemas and deterministic tests make a receiver mismatch reviewable
offline. `--base-ref` intentionally requires a caller to identify the protected
authority; a shallow or unavailable Git history fails explicitly. M1 cannot
establish release, live tenant access, host discovery, maintainer settings or
human approval.

Related evidence is held separately in
[`docs/reviews`](../reviews/2026-11-10-foundation-evidence.md) and the M1 review
record prepared for this change.
