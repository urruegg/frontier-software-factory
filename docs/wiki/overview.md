# Understand the Frontier Software Factory

- **Version:** 1.0
- **Date:** 2026-12-14
- **Author:** Frontier Software Factory maintainers
- **Status:** Current M1 overview
- **Scope:** Users, producer/receiver boundary, and implemented state
- **References:** [Wiki home](README.md), [M1 design](../specs/2026-12-13-m1-compatible-receiver-design.md), [ADR-0001](../adr/0001-m1-receiver-decisions.md)

[Wiki home](README.md) · [Setup](setup.md) · [Handover](handover.md)

## What the Factory does

Frontier Software Factory is the engineering receiver for a reviewed Frontier
Envisioning 2.0.0 Requirements Package. Envisioning records hypotheses,
business scope and handover material; the Factory separately records an
engineering specification, implementation and verification evidence.

The implemented M1 receiver checks one ordinary-file RP revision. It validates
the locked schema and deterministic Markdown projection, the external export
receipt, inventoried attachments, references, supersession, sign-off binding,
coverage and immutability. It does not fetch a package, unpack an archive,
repair data, or turn technical validation into a decision.

## Producer and receiver

For a fictitious Caldova Industrial AG engagement, the producer supplies a
fresh output directory and a separately located receipt:

```text
<caller-selected-parent>/
  <fresh-export-destination>/
    requirements-package.json
    requirements-package.md
    attachments/
      ...
  <external-receipt>.json
```

The external receipt sits outside the producer output directory as a sibling
of that directory, retains the caller-selected filename and is transferred
separately. The receiver stores a new revision below
`docs/intake/records/RP-YYYY-nnn/rN/`, with normalised receiver filenames and
unchanged bytes. The exact map and command are in the
[handover guide](handover.md); the [intake contract](../intake/README.md) is
authoritative.

## Who acts at each stage

| Axis | Accountable action |
|---|---|
| Technical validation | The offline receiver checks the supplied revision and reports deterministic coverage or a fixed `RP_*` diagnostic. |
| Human decision | A human performs Triage and decides disposition, baseline acceptance and whether work may proceed. |
| Repository control | Maintainers control issue/PR creation, protections, labels, approval and merge. |
| Host/tenant evidence | A person or host separately proves Copilot discovery, Microsoft 365 access, tenant behaviour and live integration. |
| Release action | A maintainer separately authorises and performs release or deployment. |

A matching hash, a passing check and business sign-off are not interchangeable.
None is, by itself, implementation permission.

## Implemented versus later work

M1 is intentionally narrow. A later Capability Baseline can be supplied as a
fixture for validation-only compatibility checking; M1 does not persist,
project, emit or submit that baseline. Gate Spec, Triage, issue creation,
engineering plans and an independent Capability Baseline returned to Envisioning
remain later or separately evidenced work.

## Choose the destination

Confirm the intended repository, owner, visibility, classification, transfer
permission and exact RP revision before creating anything. Then follow
[setup](setup.md). A customer may choose the repository name and use this
template, but the template does not grant permission or configure repository
governance automatically.

Next: [Set up a factory repository](setup.md)
