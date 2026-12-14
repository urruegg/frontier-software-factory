# Understand the RP and Capability Baseline contracts

- **Version:** 1.0
- **Date:** 2026-12-14
- **Author:** Frontier Software Factory maintainers
- **Status:** Current M1 contract guide
- **Scope:** RP semantics, identity, coverage, sign-off and validation-only Capability Baseline input
- **References:** [Wiki home](README.md), [Intake contract](../intake/README.md), [M1 receiver ADR](../adr/0001-m1-receiver-decisions.md), [M1 design](../specs/2026-12-13-m1-compatible-receiver-design.md)

[Wiki home](README.md) · [Handover](handover.md) · [Engineering](engineering.md)

## Requirements Package

The Requirements Package (RP) is the reviewed, locked v2.0.0 contract that
crosses the Envisioning/Factory boundary. It consists of canonical
`package.json`, its exact deterministic `package.md` projection, the producer's
external export receipt and every inventoried attachment. Copy them by the
[handover map](handover.md); M1 does not repair or regenerate producer output.

The naming profile is part of the package and constrains identifiers and
terminology across the package, its projection and later references. The RP
identity has the form `RP-YYYY-nnn`; the receiver path must agree exactly with
that `rp_id` and integer `revision`, using
`docs/intake/records/<rp_id>/r<revision>`. A path, package, receipt or reference
that names another identity or revision is a contract error, not a reason to
rename history speculatively.

Ordinary case-sensitive RP references must identify the intended source and
source version. The Compatibility Baseline check is additionally case-collision
safe: it resolves Subsystem and Work Package IDs case-insensitively only after
rejecting any two authored IDs that case-fold to the same identity.

## Revision and supersession rules

An eligible revision is added beside, not over, previous revisions. Merged
`rN` paths are immutable: do not edit, delete, move or extend them. Merged
history is compared against the caller-supplied `--base-ref`; the receiver does
not infer an authoritative branch from the current working tree. Supersession
must form valid RP history and references must resolve to the declared source
versions.

## Coverage and sign-off

Each selected acceptance criterion must have exactly one in-scope Work Package
coverage edge with role `PRIMARY`; zero or more than one is a gap. Excluded
criteria are reported as `Not assessed`, not silently treated as met. The
coverage report is deterministic evidence of the receiver result, not an
approval or implementation decision.

Business sign-off binds the reviewed material inventory and, when present, the
ordered readiness facts through recorded hashes. This proves consistency of the
supplied fields. It does not authenticate a signer, approve a Gate Spec, accept
a baseline or authorise implementation.

## External receipt and attachments

The external receipt remains outside the producer output directory and retains
the producer caller's filename. At the receiver it is copied unchanged to
`receipt.json`. Its package revision, output and material inventories,
statuses, sizes, modes and hashes must agree with the supplied files.

Inventoried attachment paths remain unchanged below `attachments/`. The
receiver rejects unsafe or colliding paths, unsupported types and archives.
HTML is admitted only as passive inventoried `mockup` data; intake never renders
or executes it.

## Capability Baseline: validation only

M1 can validate a caller-supplied Capability Baseline fixture against an RP.
The baseline must conform to its schema, bind to the package revision and use
valid Subsystem and Work Package references. Completed records require
evidence. A `CB_*` result is a diagnostic for that fixture; a successful result
is only compatibility evidence.

This route does **not** accept, create, save, project, emit or submit a
Capability Baseline, create an engineering record or authorise a gate. No
native Wiki publication is performed either: the repository pages are the
canonical wiki source until a separate maintainer publication process records
adapted links and remote evidence.

Next: [Follow the engineering lifecycle](engineering.md)
