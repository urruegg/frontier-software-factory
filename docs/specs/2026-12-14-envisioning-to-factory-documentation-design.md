# Envisioning-to-Factory documentation and wiki design

| Field | Value |
|---|---|
| Version | 0.1 |
| Date | 2026-12-14 |
| Status | Design and implementation plan approved by the maintainer on 2026-12-14 |
| Issue | [Factory #4](https://github.com/urruegg/frontier-software-factory/issues/4) |
| Idea | [Documentation intake](../ideas/2026-12-14-envisioning-to-factory-documentation.md) |
| Plan | [Documentation implementation plan](../plans/2026-12-14-envisioning-to-factory-documentation-plan.md) |
| Sprint | [SPRINT-002](../sprints/SPRINT-002-envisioning-to-factory-documentation.md) |
| Related receiver | [Factory #2](https://github.com/urruegg/frontier-software-factory/issues/2) |

## Intent

Make the Frontier Software Factory understandable as the engineering receiver
for a reviewed Frontier Envisioning handover. The documentation should let a
solution engineer, programme lead or coding agent follow one consistent route
without confusing Envisioning evidence, a Requirements Package, a repository
baseline, a GitHub issue and an implementation gate.

## Why

The M1 receiver already implements the core seam. Its current documentation
still starts with “Frontier Agent Factory”, legacy Work IQ intake and loose
artifact roles, then introduces the M1 receiver as a secondary subsection.
This understates the product: the factory now receives a strict, versioned
Requirements Package from Frontier Envisioning 2.0.0.

## Goals

- Make **Frontier Software Factory** the current product name everywhere in
  active documentation.
- Describe one end-to-end path from the Frontier Envisioning `outcome` folder
  into a newly generated factory repository.
- Show the exact file set that crosses the seam and why each file exists.
- Explain the human Triage and Gate Spec boundary without treating the package
  or business sign-off as implementation permission.
- Explain the later Capability Baseline return flow.
- Provide a complete `docs/wiki/` reader journey modelled on the Frontier
  Envisioning wiki structure.
- Make troubleshooting point to the exact `RP_*` and `CB_*` diagnostics.

## Non-goals

- Changing the receiver schema, validator or CLI.
- Adding issue creation, Triage automation, Gate Spec workflows or release
  automation.
- Restoring repository bootstrap ZIP behavior.
- Creating a hosted wiki site or publishing the native GitHub Wiki.
- Altering the already merged M1 receiver decisions.

## Anti-goals

- Calling an export, hash or successful local check “approved” or “handed over”.
- Treating Markdown as a second authority beside canonical JSON.
- Treating Work IQ retrieval as the primary 2.0 handover format.
- Presenting `.html` mockups as executable content.
- Describing the factory as a runtime, deployment system or tenant loader.
- Copying real customer names or private source references.

## Audiences

| Reader | Main question |
|---|---|
| Solution engineer | How do I copy a reviewed outcome into a new Factory repository? |
| Programme lead | What has been handed over, by whom, and at which human gate? |
| Factory maintainer | Which checks, profiles, releases and server controls are required? |
| Coding agent | Which files define requirements, which rules apply, and where may I write? |
| Reviewer | How do I distinguish evidence, approval, code validation and release? |

## Approaches

| Approach | Benefit | Limitation | Decision |
|---|---|---|---|
| Patch the README and onboarding only | Fast and low maintenance | Leaves intake and troubleshooting split across incompatible stories; no wiki journey | Reject |
| Canonical docs + full wiki reader journey | One documented method across repo, docs and wiki; buildable with links and checks | Requires coordinated edits and a page-coverage test | **Selected** |
| Canonical docs plus native Wiki publication | Strongest immediate reader experience | Publishing is a separate maintainer action and would mix documentation work with repository/wiki-side effects | Defer to a separate authorised task |

## Selected design

### 1. One primary handover story

Every active entry point uses the same sequence:

```text
Frontier Envisioning outcome
  -> reviewed Requirements Package revision
  -> customer chooses repository name and uses this template
  -> unchanged RP files committed in an intake pull request
  -> sdlc-intake validation
  -> human Triage decision
  -> approved specification and test-first implementation plan
  -> governed code/review/test loop
  -> Capability Baseline returned as independent evidence
```

The documentation explicitly distinguishes:

- **source artefacts** in the Envisioning `outcome` folder;
- the **external export receipt** and canonical package;
- the repository's **accepted RP record**;
- GitHub issues and plans created later by the receiver;
- the independent **Capability Baseline** returned to Envisioning.

Only the RP crosses into engineering. In the implemented M1 receiver, a
Capability Baseline is accepted only as validation input for a compatibility
fixture. M1 does not persist, emit, submit or project it. The wiki documents the
later independent evidence flow without claiming that this repository already
implements those return actions.

### 2. Exact package shown in the guide

The handover page displays the producer set:

```text
<fresh-export-destination>/
  requirements-package.json
  requirements-package.md
  attachments/
    ...
  <external-receipt>.json
```

and the receiver layout:

```text
docs/intake/records/RP-YYYY-nnn/rN/
  package.json
  package.md
  receipt.json
  attachments/
```

The copy map is:

| Producer file | Receiver file | Byte rule |
|---|---|---|
| `requirements-package.json` | `package.json` | Exact bytes |
| `requirements-package.md` | `package.md` | Exact bytes |
| Producer's caller-named external receipt | `receipt.json` | Exact bytes |
| Each inventoried attachment | Same relative path below `attachments/` | Exact bytes |

The filenames are normalised for the receiver layout; the content is not
rewritten. The external receipt is outside the producer output directory and
may have any caller-selected filename. Documentation must show a positive
hash-comparison example for every row.

The documentation must say:

- JSON is canonical;
- Markdown is a deterministic reading projection;
- the external receipt proves the exported output set;
- attachments retain their reviewed bytes and roles;
- the naming profile constrains terminology;
- a later revision lands beside, never on top of, the previous one;
- there is no ZIP intake route.

The current legacy 1.x route remains documented in a clearly labelled
compatibility section, not in the primary kick-start.

### 3. Kick-start a new factory repository

The setup guide starts with:

1. Confirm the exact RP revision, sharing approvals, classification and
   intended destination.
2. Create a repository with **Use this template** and choose the repository
   name under the customer's own governance.
3. Apply maintainer controls and configure the selected Copilot/development
   host.
4. Add the unchanged package and receipt in a new intake branch.
5. Run the RP receiver command with an explicit protected `--base-ref`.
6. Review the deterministic acceptance-coverage report.
7. Obtain a human Triage decision.
8. Create the accepted engineering specification, plan and later work items.

The guide must not claim that using the template names, configures or authorises
the repository automatically. Triage, Gate Spec and the Work Package issue
creation shown in the conceptual lifecycle are future human-controlled
activities, not actions automated by M1.

### 4. Human gates and state axes

Documentation uses two separate authorities:

- Envisioning records hypotheses, reviewed business scope and handover material.
- The Factory records engineering specification, implementation and evidence.

Business sign-off on an RP is not Gate Spec. A package hash is not a human
approval. A passing offline check is not a merge, release or host-acceptance
decision. The wiki uses explicit labels:

- **Technical validation**
- **Human decision**
- **Repository control**
- **Host/tenant evidence**
- **Release action**

### 5. Full wiki reader journey

Create these canonical pages:

| Page | Reader outcome |
|---|---|
| `docs/wiki/README.md` | Choose a journey and understand scope/authority |
| `overview.md` | Understand the repository, users, receiver boundary and current M1 state |
| `setup.md` | Create a repository from the template and prepare local/Copilot tooling |
| `handover.md` | Move one Envisioning RP revision into the Factory and interpret the result |
| `contracts.md` | Understand RP, naming profile, receipt, baseline and ID/case rules |
| `engineering.md` | Move from accepted handover to specification, test-first plan, implementation and checks |
| `troubleshooting.md` | Diagnose `RP_*`, `CB_*`, path, immutability and host/setup failures |

Each page has repository-standard metadata, direct references to the
authoritative docs and a clear next-page link. The six metadata fields are
Version, Date, Author, Status, Scope and References. The wiki index states the
canonical page count and names the native Wiki as a separate mirror boundary.

### 6. Current files to update

| File | Required change |
|---|---|
| `README.md` | Current Frontier Software Factory name, RP-first flow, quick start and wiki map |
| `docs/README.md` | Reader/role routes into the handover, wiki and current M1 receiver |
| `docs/engineering/onboarding.md` | “Use this template” plus RP intake as the first project flow |
| `docs/intake/README.md` | RP receiver first; legacy 1.x, Work IQ and starter ZIP only as compatibility routes |
| `docs/engineering/superpowers.md` | Reference the wiki engineering route and exact work-package boundary |
| `docs/templates/evidence.md` | Link the receiver compatibility result and wiki handover evidence |
| `tests/test_docs_wiki.py` | Require canonical page inventory, metadata, navigation and exact handover links |

The seven new wiki paths are `README.md`, `overview.md`, `setup.md`,
`handover.md`, `contracts.md`, `engineering.md` and `troubleshooting.md`.

Historical foundation design, plan, review and ADR evidence stays unchanged.
No broad rewrite of all historical references is part of this package.

### 7. Documentation verification

Add a focused repository test that:

- requires all seven wiki pages;
- verifies each page has metadata and at least one `Wiki`/`Back` navigation
  link;
- verifies the root README links the handover page and wiki;
- verifies the intake page places the RP route before legacy compatibility;
- verifies the exact producer-to-receiver filename map and the required
  `--base-ref` command are present in the handover page;
- verifies all local wiki links and anchors resolve and the seven-page inventory
  is exact;
- verifies every implemented `RP_*` diagnostic is named in troubleshooting:
  `RP_SCHEMA`, `RP_PROJECTION`, `RP_RECEIPT`, `RP_INVENTORY`,
  `RP_REFERENCE`, `RP_SUPERSESSION`, `RP_COVERAGE`, `RP_SIGNOFF`,
  `RP_IMMUTABLE`, `RP_ATTACHMENT`;
- verifies every implemented `CB_*` diagnostic is named:
  `CB_SCHEMA`, `CB_REFERENCE`, `CB_CASE_COLLISION`, `CB_EVIDENCE`;
- verifies the active terminology check rejects “Frontier Agent Factory” in
  `README.md`, `docs/README.md`, `docs/engineering/onboarding.md`,
  `docs/intake/README.md` and every active `docs/wiki/` page, while allowing
  legacy names in historical `docs/specs/`, `docs/plans/`, `docs/reviews/`,
  ADR evidence and explicitly labelled compatibility prose.

The full offline command remains:

```text
python -m tools.dev check
```

### 8. Native Wiki publication is separate

These source pages are canonical. A later maintainer action may mirror them to
the native GitHub Wiki with:

- an exact source commit;
- adapted Wiki targets;
- sidebar/footer content;
- a complete page/anchor/image check;
- actual remote commit and rendered-page verification.

This design does not initialise, publish, update or configure a GitHub Wiki.

## Risks

| Risk | Control |
|---|---|
| Documentation implies implementation beyond M1 | State implemented, verified and future work separately on every relevant page |
| Wiki duplicates intake/ADR details and drifts | Link authority; keep procedures in one canonical page and cross-reference |
| Legacy names confuse current readers | Active pages use Software Factory; historical routes are labelled |
| A successful check is misread as approval | Repeated technical/human/repository/host boundary table |
| Native Wiki becomes an assumed second source | State canonical source and separate publication evidence |

## Approval request

The maintainer approved this design on 14 December 2026 in
[issue comment 7687362314](https://github.com/urruegg/frontier-software-factory/issues/4#issuecomment-7687362314).
Approval selects the canonical full wiki reader journey and the explicit
Envisioning-to-Factory handover story. The maintainer separately approved the
linked plan and selected subagent-driven execution on 14 December 2026. This
does not approve native Wiki publication, release or repository-setting change.
