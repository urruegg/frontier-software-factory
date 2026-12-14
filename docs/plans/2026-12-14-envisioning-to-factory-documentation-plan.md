# Envisioning-to-Factory Documentation Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Publish one current, reviewable documentation story for moving a Frontier Envisioning 2.0.0 Requirements Package into a generated Frontier Software Factory repository, with a complete canonical wiki reader journey.

**Architecture:** Keep the implemented M1 receiver as the source of truth. Add a focused documentation contract test first, then update active entry points and create seven canonical `docs/wiki/` pages. The wiki explains the external producer/receiver and human-gate flow but does not claim native Wiki publication, live host integration or implementation beyond M1.

**Tech Stack:** Markdown, Python standard-library `unittest`, existing `tools.dev.check_links`, offline repository checks.

**Spec:** `docs/specs/2026-12-14-envisioning-to-factory-documentation-design.md`

**Approval:** Maintainer-approved on 2026-12-14; subagent-driven execution
selected. This plan approval is not native Wiki publication, release, merge or
repository-setting approval.

## Global Constraints

- Work from [Factory #4](https://github.com/urruegg/frontier-software-factory/issues/4) and the approved design.
- Active reader pages use **Frontier Software Factory**; historical names remain only in provenance or explicitly labelled compatibility text.
- The implemented M1 receiver validates RP input and baseline fixtures only; it does not emit, persist or project Capability Baselines.
- The RP crosses as ordinary files. No ZIP/TAR/7z intake route is restored.
- JSON is canonical; Markdown is a deterministic projection; supplied bytes are unchanged.
- Triage and Gate Spec are later human-controlled activities, not automated M1 behavior.
- Native GitHub Wiki publication, repository settings, releases, tags, merge and approval remain human-only.
- Use only Caldova Industrial AG for examples.
- Finish with `python -m tools.dev check`.

## Review Focus

1. A page can render the producer and receiver filenames inconsistently; the exact mapping test must compare all four rows.
2. A reader can mistake successful schema validation for human approval; every guide must distinguish technical validation, human decision and repository control.
3. A wiki page can become an undocumented second source; the index and each page must identify canonical authority and native-publication limits.
4. A diagnostic rename can drift from the implemented CLI; the troubleshooting contract must assert every `RP_*` and `CB_*` category.
5. Legacy 1.x language can silently outrank the current RP route; the test must assert RP-first ordering in active entry points.

---

### Task 1: Add the documentation contract

**Files:**
- Create: `tests/test_docs_wiki.py`

**Interfaces:**
- Consumes: active reader pages and the approved seven-page `docs/wiki/` inventory.
- Produces: deterministic failing assertions for page existence, metadata, navigation, route ordering, terminology and diagnostic coverage.

- [ ] **Step 1: Write the failing wiki inventory test**

  Assert the exact seven page set:
  `README.md`, `overview.md`, `setup.md`, `handover.md`, `contracts.md`,
  `engineering.md`, `troubleshooting.md`.

- [ ] **Step 2: Add metadata and navigation tests**

  For every wiki page, require the six fields `Version`, `Date`, `Author`,
  `Status`, `Scope`, `References`, at least one link back to `README.md`, and a
  forward `Next:` link except the troubleshooting terminal page.

- [ ] **Step 3: Add route and terminology tests**

  Require the RP route to occur before “legacy” in `docs/intake/README.md`;
  require exact `Frontier Software Factory` headings in active entry points;
  reject “Frontier Agent Factory” in the active allowlist except compatibility
  sections labelled `Legacy`.

- [ ] **Step 4: Add handover and diagnostic tests**

  Require the exact four-row producer/receiver filename map, `--base-ref`,
  `package.json`, `package.md`, `receipt.json`, all ten `RP_*` categories and
  all four `CB_*` categories.

- [ ] **Step 5: Run the new test and confirm RED**

  Run: `python -m unittest tests.test_docs_wiki -v`

  Expected: failures for missing `docs/wiki/` pages and stale active
  terminology.

- [ ] **Step 6: Commit the contract**

  Commit only `tests/test_docs_wiki.py` with issue #4 in the message body.

### Task 2: Make active entry points RP-first

**Files:**
- Modify: `README.md`
- Modify: `docs/README.md`
- Modify: `docs/engineering/onboarding.md`
- Test: `tests/test_docs_wiki.py`

**Interfaces:**
- Consumes: the red documentation contract from Task 1.
- Produces: current root/setup routes into the wiki and RP handover.

- [ ] **Step 1: Rewrite the root overview**

  Change the heading and summary to Frontier Software Factory. Add a compact
  Envisioning outcome → RP → template → intake PR → human Triage flow and link
  `docs/wiki/README.md` plus `docs/wiki/handover.md`.

- [ ] **Step 2: Add reader routes to `docs/README.md`**

  Add start paths for solution engineers, programme leads, maintainers and
  reviewers, with the wiki as the first handover journey and the detailed
  intake contract as the authority.

- [ ] **Step 3: Make onboarding begin with the RP handover**

  Add “Use this template” after confirming the selected RP destination. Move
  loose-file Work IQ acquisition and legacy 1.x paths behind the M1 receiver
  route without deleting their evidence.

- [ ] **Step 4: Run focused documentation tests**

  Run: `python -m unittest tests.test_docs_wiki -v`

  Expected: entry-point, RP-first and terminology checks pass; wiki inventory
  remains red until Tasks 4-5.

- [ ] **Step 5: Commit the entry-point documentation**

  Commit the three reader files.

### Task 3: Rewrite the intake story around the exact handover

**Files:**
- Modify: `docs/intake/README.md`
- Modify: `docs/templates/evidence.md`
- Test: `tests/test_docs_wiki.py`

**Interfaces:**
- Consumes: the RP-first entry points from Task 2 and the implemented M1 CLI
  behavior.
- Produces: exact producer/receiver layout, byte-preserving copy map, human
  Triage boundary and truthful compatibility evidence.

- [ ] **Step 1: Add the producer-to-receiver mapping**

  Document the four exact map rows: canonical JSON to `package.json`,
  projection to `package.md`, caller-named receipt to `receipt.json`, and each
  inventoried attachment to `attachments/`; all bytes unchanged.

- [ ] **Step 2: Move legacy intake behind compatibility labels**

  Rename the current loose-file route as legacy/selected-artifact acquisition.
  Keep Work IQ and 1.x starter compatibility, but state the 2.0 RP route first.

- [ ] **Step 3: Explain technical and human boundaries**

  Add separate tables for technical receiver validation, human Triage, Gate
  Spec, repository controls and release action. State that M1 does not create
  issues or accept a baseline.

- [ ] **Step 4: Update the evidence template**

  Link the exact RP receiver result, validation command, base ref, result
  categories and unperformed human/host actions.

- [ ] **Step 5: Run focused tests and links**

  Run: `python -m unittest tests.test_docs_wiki -v`

  Expected: handover-map and boundary assertions pass.

- [ ] **Step 6: Commit the intake documentation**

  Commit the intake and evidence-template changes.

### Task 4: Create the wiki landing and first-use journey

**Files:**
- Create: `docs/wiki/README.md`
- Create: `docs/wiki/overview.md`
- Create: `docs/wiki/setup.md`
- Create: `docs/wiki/handover.md`
- Test: `tests/test_docs_wiki.py`

**Interfaces:**
- Consumes: current root/onboarding/intake routes from Tasks 2-3.
- Produces: the reader path from “what is this?” to “start an intake PR”.

- [ ] **Step 1: Create the wiki landing and overview**

  Add six-field metadata, audience choices, implemented-versus-future status,
  page navigation and product authority links.

- [ ] **Step 2: Create setup guidance**

  Explain destination choice, “Use this template”, maintainer controls,
  offline tooling, Copilot host discovery and Work IQ as an optional interactive
  route.

- [ ] **Step 3: Create the detailed handover page**

  Use a Caldova example to show the outcome files, file copy map, branch layout,
  `requirements-package` command, coverage output, immutable revision rule and
  human Triage decision.

- [ ] **Step 4: Add the validation and native Wiki boundary**

  State that these are canonical repository pages; native GitHub Wiki
  publication needs an exact source commit and separate maintainer evidence.

- [ ] **Step 5: Run wiki contract tests**

  Run: `python -m unittest tests.test_docs_wiki -v`

  Expected: the four new pages satisfy metadata/navigation rules; remaining
  contract/troubleshooting pages remain red.

- [ ] **Step 6: Commit the first wiki slice**

  Commit these four wiki pages.

### Task 5: Create contracts, engineering and troubleshooting journey

**Files:**
- Create: `docs/wiki/contracts.md`
- Create: `docs/wiki/engineering.md`
- Create: `docs/wiki/troubleshooting.md`
- Modify: `docs/engineering/superpowers.md`
- Test: `tests/test_docs_wiki.py`

**Interfaces:**
- Consumes: the first-use wiki pages and receiver behavior from Tasks 2-4.
- Produces: contract interpretation, later engineering lifecycle and exact
  diagnostic recovery.

- [ ] **Step 1: Create the contracts page**

  Explain RP, naming profile, external receipt, ID/case rules, exact-one
  PRIMARY coverage, revisions, sign-off and validation-only baseline input.

- [ ] **Step 2: Create the engineering page**

  Explain accepted handover → specification → approved plan → test-first
  implementation → review → release as separate human-gated states. Link the
  repository-local Superpowers method.

- [ ] **Step 3: Create troubleshooting coverage**

  Add one table row for every `RP_*` and `CB_*` category, its evidence to
  inspect, the allowed repair and the stop/escalate boundary.

- [ ] **Step 4: Connect engineering guidance to the wiki**

  Add the wiki route to `docs/engineering/superpowers.md` without weakening
  its live-acceptance and human-approval warnings.

- [ ] **Step 5: Run the complete documentation contract**

  Run: `python -m unittest tests.test_docs_wiki -v`

  Expected: all seven wiki, filename-map, navigation, terminology and
  diagnostic assertions pass.

- [ ] **Step 6: Commit the second wiki slice**

  Commit these four files.

### Task 6: Verify and prepare the documentation PR

**Files:**
- Create: `docs/reviews/2026-12-14-envisioning-to-factory-documentation-evidence.md`
- Modify: `docs/sprints/SPRINT-002-envisioning-to-factory-documentation.md`

**Interfaces:**
- Consumes: the complete documentation branch and Task 1-5 test evidence.
- Produces: reproducible offline evidence and a clear human publication
  boundary.

- [ ] **Step 1: Run the focused documentation contract**

  Run: `python -m unittest tests.test_docs_wiki -v`

  Expected: all documentation tests pass.

- [ ] **Step 2: Run the full offline repository gate**

  Run: `python -m tools.dev check`

  Expected: `Offline foundation check passed`; record exact test/skip counts
  and separately record unavailable live-access, host-discovery and human
  approval evidence.

- [ ] **Step 3: Record the reviewed reader journey**

  Add the exact page inventory, commands, result counts, unexecuted native Wiki
  publication steps and known limitations to the review document.

- [ ] **Step 4: Update sprint status**

  Mark completed technical items as implemented only after the checks above;
  keep native Wiki publication, maintainer merge and any release action
  unexecuted.

- [ ] **Step 5: Run an independent review before completion**

  Use a read-only Factory Reviewer against the approved design, plan and branch
  diff. Do not report advisory review as human approval.

- [ ] **Step 6: Commit the evidence**

  Commit the review and sprint evidence with issue #4 in the body.
