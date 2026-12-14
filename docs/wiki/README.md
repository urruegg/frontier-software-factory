# Frontier Software Factory wiki

- **Version:** 1.0
- **Date:** 2026-12-14
- **Author:** Frontier Software Factory maintainers
- **Status:** Canonical repository source
- **Scope:** Wiki landing page and first-use journey for M1
- **References:** [Documentation design](../specs/2026-12-14-envisioning-to-factory-documentation-design.md), [M1 receiver ADR](../adr/0001-m1-receiver-decisions.md), [intake contract](../intake/README.md)

[Wiki home](README.md) · [Overview](overview.md) · [Setup](setup.md) · [Handover](handover.md)

## Choose your journey

| Reader | Start here |
|---|---|
| Customer or solution owner | [Overview](overview.md) |
| Maintainer creating a repository | [Set up](setup.md) |
| Engineer receiving Envisioning output | [Handover](handover.md) |
| Reviewer checking the exact contract | [Intake authority](../intake/README.md) |

The current end-to-end route is:

```text
Frontier Envisioning outcome
  -> reviewed Requirements Package revision
  -> choose a destination and use this template
  -> unchanged RP files in an intake pull request
  -> M1 receiver validation
  -> human Triage decision
  -> later approved engineering specification and test-first plan
```

Only the Requirements Package (RP) crosses from Envisioning into engineering.
M1 validates that supplied input offline. It does not create work, accept a
baseline, approve implementation, persist or emit a Capability Baseline,
release software, or prove live host or tenant behaviour.

## Status and authority

The repository and linked product authorities distinguish implemented checks
from future work:

- **Implemented:** locked v2.0.0 schema checks, deterministic projection,
  receipt and attachment inventory checks, reference and sign-off checks,
  immutability checks against an explicit base ref, fixed diagnostics, and an
  acceptance-coverage report.
- **Validation only:** a supplied Capability Baseline fixture can be checked
  for compatibility against a package. It is neither saved nor emitted.
- **Future or separate:** human Triage, Gate Spec, Work Package issue creation,
  implementation, independent Capability Baseline production, host validation
  and release.

The [root product page](../../README.md), [documentation index](../README.md),
[engineering onboarding](../engineering/onboarding.md) and
[intake contract](../intake/README.md) are product-authority routes. M1 behaviour
and the byte-preserving file map in this wiki are subordinate to the intake
contract and [M1 design](../specs/2026-12-13-m1-compatible-receiver-design.md).

## Canonical source, not native Wiki publication

These seven repository pages are the canonical wiki source. They are not a
published native GitHub Wiki. Publication to a native Wiki is a separate
maintainer action requiring an exact source commit, adapted Wiki links,
sidebar/footer work, page/link/anchor checks, and evidence from the remote
rendered result.

Next: [Understand the Factory](overview.md)
