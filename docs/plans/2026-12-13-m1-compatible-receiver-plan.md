# M1 Compatible Requirements Package Receiver Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the first compatible receiver for published Frontier Envisioning 2.0.0 Requirements Package revisions without implementing the later SDLC control plane.

**Architecture:** The factory vendors the three immutable plugin schemas, validates RP records through a focused Python module, and compares content with the protected-branch Git tree for revision immutability. Legacy intake remains separate, all commands are offline and deterministic, and generated diagnostics carry stable categories rather than success-shaped fallbacks.

**Tech Stack:** Python 3.11+, `jsonschema` 4.25.1, standard-library Git subprocesses, `unittest`, Markdown and JSON fixtures.

**Spec:** `docs/specs/2026-12-13-m1-compatible-receiver-design.md`

| Field | Value |
|---|---|
| Version | 0.1 |
| Date | 2026-12-13 |
| Status | Draft; explicit human plan approval pending |
| Issue | [Factory #2](https://github.com/urruegg/frontier-software-factory/issues/2) |
| Owner | `@urruegg` |
| Scope | M1 model pin, vendored contracts, RP intake, compatibility fixtures and preparation documents |

## Global Constraints

- Work from [Factory #2](https://github.com/urruegg/frontier-software-factory/issues/2) and the approved design; issue creation is not readiness approval.
- Use Python 3.11+ and the existing `jsonschema==4.25.1`; add no network, tenant, archive or execution dependency.
- Keep the legacy 1.0 intake read-only and preserve existing accepted records.
- Store RP revisions as ordinary files under `docs/intake/records/RP-YYYY-nnn/rN/`; never accept a ZIP as input.
- HTML is accepted only as an opaque, safely bounded `mockup`; it is never rendered or executed.
- Every custom-agent profile and delegated-work instruction pins `mai-code-2`.
- Do not close PR #1, change repository settings, create a tag/release, merge, approve or apply protected labels.
- Finish with `python -m tools.dev check`; do not claim host discovery, release or human approval from offline evidence.

## Review Focus

1. A malformed or case-colliding RP reference must fail explicitly; tests mutate qualified and unqualified references in `test_requirements_intake.py`.
2. A base-tree revision edit must fail even when content still validates; temporary Git tests cover modification and deletion.
3. Receipt and inventory hashes must not be trusted after a byte change; targeted tests mutate one package, Markdown and attachment byte each.
4. Unsafe HTML must remain data-only; active-element and size tests run without rendering the file.
5. A model-less custom agent must block the repository check; the profile-policy test uses a temporary missing-model profile.

---

### Task 1: Add the MAI Code 2 policy test

**Files:**
- Modify: `tests/test_dev.py`
- Modify: `.github/agents/planner.agent.md`
- Modify: `.github/agents/builder.agent.md`
- Modify: `.github/agents/reviewer.agent.md`
- Modify: `AGENTS.md`
- Modify: `.github/copilot-instructions.md`

**Interfaces:**
- Consumes: repository-owned `.github/agents/*.agent.md` files.
- Produces: deterministic policy function `dev.check_agent_models(root: Path) -> list[str]` for later inclusion in `dev.check`.

- [ ] **Step 1: Add `test_agent_model_pin_rejects_missing_or_wrong_model`**

  Create a temporary `.github/agents/example.agent.md`, call `dev.check_agent_models`, and assert that missing `model` and `model: gpt-6-sol` each return a diagnostic naming the file, while `model: mai-code-2` returns `[]`.

- [ ] **Step 2: Run the focused test and confirm RED**

  Run: `python -m unittest tests.test_dev.DevTests.test_agent_model_pin_rejects_missing_or_wrong_model -v`

  Expected: `AttributeError` because `dev.check_agent_models` does not exist.

- [ ] **Step 3: Implement `check_agent_models(root)` and add it to `check`**

  Parse only the first YAML-like frontmatter block, compare exact `model: mai-code-2`, report duplicate/missing delimiters and never accept a model value from the Markdown body.

- [ ] **Step 4: Pin all three custom-agent profiles and delegated-work instructions**

  Add `model: mai-code-2` to each agent frontmatter. Add a short requirement to `AGENTS.md` and `.github/copilot-instructions.md` that custom-agent and delegated work use `mai-code-2` unless the person explicitly overrides it for a task.

- [ ] **Step 5: Run focused and repository-policy tests**

  Run: `python -m unittest tests.test_dev.DevTests -v`

  Expected: all `DevTests` pass, including the temporary missing/wrong-model cases.

### Task 2: Vendor and lock the published schemas

**Files:**
- Create: `docs/intake/schemas/requirements-package.schema.json`
- Create: `docs/intake/schemas/naming-profile.schema.json`
- Create: `docs/intake/schemas/capability-baseline.schema.json`
- Create: `docs/intake/schemas/schemas.lock.json`
- Create: `tools/schema_contracts.py`
- Create: `tests/test_schema_contracts.py`
- Modify: `tools/dev.py`

**Interfaces:**
- Consumes: exact schema bytes from Frontier Envisioning `v2.0.0`.
- Produces: `schema_contracts.check_lock(root: Path) -> list[str]`, `schema_contracts.schema(root, identity: str) -> dict`.

- [ ] **Step 1: Add lock-integrity and identity tests**

  Test a valid lock; a changed schema hash; a changed source tag; an unknown schema identity; unsafe `source_path`; and noncanonical lock JSON. Assert diagnostics do not echo file contents.

- [ ] **Step 2: Run the schema tests and confirm RED**

  Run: `python -m unittest tests.test_schema_contracts -v`

  Expected: import error for `tools.schema_contracts`.

- [ ] **Step 3: Copy the three exact 2.0.0 schema files and create the lock**

  Use the paths fixed by the approved design. Record `source_tag: v2.0.0`, sorted schema rows, exact `source_path`, and lowercase SHA-256.

- [ ] **Step 4: Implement bounded lock loading and validation**

  Reject links, oversized files, duplicate JSON keys, unknown identity, missing files, unsafe source paths and changed SHA-256. Use no network.

- [ ] **Step 5: Integrate lock checking into `dev.check`**

  Add the schema lock check before optional subprocess checks and add the new files to `REQUIRED_FILES`.

- [ ] **Step 6: Verify schema task**

  Run: `python -m unittest tests.test_schema_contracts tests.test_dev -v`

  Expected: all focused tests pass.

### Task 3: Add deterministic RP fixtures and projection tests

**Files:**
- Create: `tests/fixtures/requirements/valid-r1/package.json`
- Create: `tests/fixtures/requirements/valid-r1/package.md`
- Create: `tests/fixtures/requirements/valid-r1/receipt.json`
- Create: `tests/fixtures/requirements/valid-r1/attachments/service-review.html`
- Create: `tests/fixtures/requirements/valid-r2/package.json`
- Create: `tests/fixtures/requirements/valid-r2/package.md`
- Create: `tests/fixtures/requirements/valid-r2/receipt.json`
- Create: `tests/test_requirements_intake.py`
- Create: `tools/requirements_projection.py`

**Interfaces:**
- Consumes: canonical `frontier-requirements-package/1.0` values and one naming profile.
- Produces: `requirements_projection.markdown(package: dict, profile: dict) -> bytes` and `requirements_projection.verify(package, markdown, profile) -> None`.

- [ ] **Step 1: Add exact projection tests**

  Load `valid-r1/package.json`, generate bytes, compare them byte-for-byte with `package.md`, mutate one package field and assert `RP_PROJECTION` from the verifier. Use only Caldova examples.

- [ ] **Step 2: Run the projection test and confirm RED**

  Run: `python -m unittest tests.test_requirements_intake.RequirementsProjectionTests -v`

  Expected: import error for `tools.requirements_projection`.

- [ ] **Step 3: Implement the deterministic Markdown projection**

  Fix UTF-8, LF-only output, trailing LF, canonical RP/Feature/Acceptance/Subsystem/WP section order and profile display terms. Never repair supplied Markdown.

- [ ] **Step 4: Run projection tests**

  Run: `python -m unittest tests.test_requirements_intake.RequirementsProjectionTests -v`

  Expected: all projection cases pass.

### Task 4: Implement RP, receipt and package-binding validation

**Files:**
- Create: `tools/requirements_intake.py`
- Modify: `tools/intake.py`
- Modify: `tests/test_requirements_intake.py`

**Interfaces:**
- Consumes: one record directory, a mandatory base Git ref and the `schema_contracts` module.
- Produces: `requirements_intake.validate_record(root: Path, record: Path, base_ref: str) -> dict` and CLI output JSON; invalid input raises the specific `RequirementsIntakeError`.

- [ ] **Step 1: Add package, receipt, reference and sign-off RED tests**

  Cover valid r1/r2; changed package bytes without updated Markdown; output-manifest mismatch; attachment hash mismatch; unknown or ambiguous unqualified reference; qualified reference to an absent revision; zero/multiple PRIMARY coverage; scope change on the same RP; malformed and correctly rebound business sign-off; copied old sign-off; duplicate JSON keys and unknown schema fields.

- [ ] **Step 2: Add the `requirements-package` parser to `tools.intake`**

  Add positional `record` and required `--base-ref`. Keep existing `validate` and `hash` commands unchanged.

- [ ] **Step 3: Run the focused suite and confirm RED**

  Run: `python -m unittest tests.test_requirements_intake.RequirementsIntakeTests -v`

  Expected: import or missing-command failures.

- [ ] **Step 4: Implement strict record loading and receipt validation**

  Validate package and profile schemas, re-project Markdown, require exact receipt fields and statuses, recompute receipt output and material inventories, verify bytes/modes and reject a ZIP or unsafe path. Emit only the fixed categories from the design.

- [ ] **Step 5: Implement reference, WBS and sign-off checks**

  Load base-tree plus incoming package records; enforce exact qualified references, globally unique unqualified references, exactly one in-scope PRIMARY, acyclic WBS/supersession relations and exact sign-off binding.

- [ ] **Step 6: Implement `RP_COVERAGE` JSON output**

  Return sorted coverage rows and `Met`, `Gap` or `Not assessed`; on a coverage gap return the same report in the nonzero CLI result.

- [ ] **Step 7: Verify package task**

  Run: `python -m unittest tests.test_requirements_intake.RequirementsIntakeTests -v`

  Expected: valid r1/r2 pass; every mutation returns its exact category.

### Task 5: Enforce attachment safety and merged-revision immutability

**Files:**
- Modify: `tools/requirements_intake.py`
- Modify: `tests/test_requirements_intake.py`

**Interfaces:**
- Consumes: Git base tree, record working-tree paths and raw attachment bytes.
- Produces: `requirements_intake.check_immutable_records(root, base_ref, record) -> None` and safe attachment validation inside `validate_record`.

- [ ] **Step 1: Add temporary-Git immutability tests**

  Create base and incoming commits in a temporary repository. Test an untouched existing r1 plus new r2 passes; an r1 byte change, deletion or replacement fails `RP_IMMUTABLE`; a missing/invalid base ref fails explicitly.

- [ ] **Step 2: Add HTML and size tests**

  Cover UTF-8 passive HTML, 1 MiB JSON/HTML boundaries, 16 MiB ordinary-document limit, script/style/form/link/iframe/active attributes, links, symlinks and archive suffixes. Assert all failures use `RP_ATTACHMENT`.

- [ ] **Step 3: Run focused tests and confirm RED**

  Run: `python -m unittest tests.test_requirements_intake.RequirementsImmutabilityTests tests.test_requirements_intake.RequirementsAttachmentTests -v`

  Expected: missing helper and category failures.

- [ ] **Step 4: Implement base-tree extraction and changed-path checks**

  Use `git rev-parse --verify`, `git ls-tree`, `git show` and `git diff --name-only` with fixed argument arrays and timeouts. Do not inspect credentials or run a shell.

- [ ] **Step 5: Implement bounded passive HTML validation**

  Parse UTF-8 bytes without loading active content; reject the fixed forbidden tags, URL-bearing attributes and style/event handlers before hashing.

- [ ] **Step 6: Verify safety task**

  Run: `python -m unittest tests.test_requirements_intake.RequirementsImmutabilityTests tests.test_requirements_intake.RequirementsAttachmentTests -v`

  Expected: all Git and attachment cases pass.

### Task 6: Add the Capability Baseline compatibility command

**Files:**
- Create: `tests/fixtures/requirements/valid-baseline.json`
- Modify: `tools/requirements_intake.py`
- Modify: `tools/intake.py`
- Modify: `tests/test_requirements_intake.py`

**Interfaces:**
- Consumes: one baseline JSON file and one canonical RP package JSON.
- Produces: `validate_baseline(root, baseline_path, package_path) -> dict`; no persisted baseline file.

- [ ] **Step 1: Add baseline compatibility tests**

  Test valid lower-token binding, uppercase mismatch that resolves by case-insensitive exact identity, RP revision mismatch, unknown Subsystem/WP, case-collision fixtures and completed record without evidence.

- [ ] **Step 2: Run the command tests and confirm RED**

  Run: `python -m unittest tests.test_requirements_intake.CapabilityBaselineTests -v`

  Expected: missing `capability-baseline` command.

- [ ] **Step 3: Implement fixture-only baseline validation**

  Validate the vendored baseline schema, bind `rp_id`, revision, Subsystem and Work Package by case-insensitive exact identity, reject collisions, and require evidence for `completed`. Do not write a baseline record.

- [ ] **Step 4: Verify baseline task**

  Run: `python -m unittest tests.test_requirements_intake.CapabilityBaselineTests -v`

  Expected: exact `CB_SCHEMA`, `CB_REFERENCE`, `CB_CASE_COLLISION` and `CB_EVIDENCE` results.

### Task 7: Record decisions and prepare the receiver handover

**Files:**
- Create: `docs/adr/<next-number>-m1-receiver-decisions.md`
- Modify: `README.md`
- Modify: `docs/intake/README.md`
- Modify: `docs/engineering/onboarding.md`
- Create: `RELEASING.md`
- Create: `docs/reviews/2026-12-13-m1-compatible-receiver-evidence.md`

**Interfaces:**
- Consumes: the focused tests and exact commands from Tasks 1-6.
- Produces: customer-neutral ADR, receiver usage, release-preparation and evidence records without performing human actions.

- [ ] **Step 1: Write the decision record and receiver guidance**

  Record D-1-D-11 at the selected M1 granularity, the exact RP commands, M1 baseline limitation, schema lock, `--base-ref` authority and no-ZIP route.

- [ ] **Step 2: Prepare human-only handover text**

  Add a `RELEASING.md` checklist, compatibility matrix for plugin `v2.0.0`, a PR #1 closing-comment draft and a repository-description update note. Do not execute them.

- [ ] **Step 3: Run link and offline checks**

  Run: `python -m tools.dev check`

  Expected: Superpowers and Work IQ offline checks, all unit tests and M1 contract fixtures pass; live discovery and human controls remain explicitly unverified.

### Task 8: Verify the whole M1 change

**Files:**
- Modify: `docs/reviews/2026-12-13-m1-compatible-receiver-evidence.md`

**Interfaces:**
- Consumes: the complete factory branch.
- Produces: evidence that an engineer or reviewer can reproduce.

- [ ] **Step 1: Run the complete factory gate**

  Run: `python -m tools.dev check`

  Expected: `Offline foundation check passed`; record exact test count and qualified skips.

- [ ] **Step 2: Record evidence and unexecuted human actions**

  Put the exact command summary, M1 fixture results and the list of PR #1 closure, metadata, tag/release, approval and merge actions still requiring a person into the evidence document.

- [ ] **Step 3: Run an independent review before completion**

  Request the repository Factory Reviewer against this plan and the diff. Do not describe its review as human approval.
