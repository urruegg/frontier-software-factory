# Releasing the factory

This checklist prepares review; it does not perform or authorize a release.
Human actions remain outstanding until a maintainer executes and verifies them.

## Compatibility

| Producer | Receiver contract | M1 result | Limitation |
|---|---|---|---|
| Frontier Envisioning plugin `v2.0.0` | Vendored RP, naming-profile and Capability Baseline schemas | Offline compatibility checks implemented | No real producer package, live host or tenant transfer is implied |
| RP producer | `frontier-requirements-package/1.0` with external `receipt.json` | Revision, projection, receipt, inventory, reference, coverage, sign-off and immutability checks | Ordinary files only; no ZIP |
| Baseline producer | `frontier-capability-baseline/1.0` | Shape, package/revision identity and evidence compatibility checks | Validation-only; no persistence or emission |

## Maintainer preparation checklist

- [ ] Review the approved design, plan and [ADR-0001](docs/adr/0001-m1-receiver-decisions.md).
- [ ] Review the exact M1 evidence record.
- [ ] Run `python -m tools.dev check` in the release candidate and record the
  exact result; do not convert offline success into live or approval claims.
- [ ] Confirm the schema lock matches the intended plugin release.
- [ ] Confirm the receiver accepts the selected unchanged RP and rejects the
  approved mutation cases.
- [ ] Obtain required code/release approvals through repository controls.
- [ ] Separately decide visibility, description, labels and customer naming.
- [ ] Create the reviewed tag and GitHub release only under explicit release
  authorization; verify the remote tag, release and live pages afterward.
- [ ] Record commit SHA, tag, release URL and verification evidence.

## Draft: PR #1 closing comment

> The M1 compatible-receiver implementation is prepared for separate human
> review. Offline evidence is recorded in the M1 review file. This comment does
> not itself close PR #1. Before closure, a maintainer must review the linked
> implementation, reconcile it with the original PR scope and execute the close
> action with any required approval. Release, repository metadata, tagging and
> approval remain separate outstanding actions.

**Not executed:** do not post or use this draft to close
[PR #1](https://github.com/urruegg/frontier-software-factory/pull/1) without
that explicit maintainer decision and verification.

## Draft: repository description update

Proposed description for maintainer review:

> Customer-neutral Frontier Software Factory for reviewed engineering baselines,
> M1 Requirements Package intake, and verifiable agent development.

**Not executed:** changing repository description or other metadata requires a
separate maintainer action and confirmation of the actual remote value.
