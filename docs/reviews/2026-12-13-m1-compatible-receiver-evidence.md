# M1 compatible receiver implementation evidence

- Date: 2026-12-13
- Status: implementation preparation evidence; human approval, live validation and release outstanding
- Scope: [approved design](../specs/2026-12-13-m1-compatible-receiver-design.md) and [implementation plan](../plans/2026-12-13-m1-compatible-receiver-plan.md)
- Decision: [ADR-0001](../adr/0001-m1-receiver-decisions.md)

## Implemented interfaces

Tasks 1-6 implemented:

```text
python -m tools.intake requirements-package docs/intake/records/RP-YYYY-nnn/rN --base-ref <commit-or-ref>
python -m tools.intake capability-baseline <baseline.json> --package <record>/package.json>
```

The receiver vendors the exact plugin `v2.0.0` schema bytes through a SHA-256
lock; requires `--base-ref`; compares canonical JSON and receipt evidence with
projection, inventory and base-tree state; validates references, PRIMARY
coverage and sign-off; and rejects archives or active HTML. The baseline command
is explicitly non-persistent and does not emit baseline records.

## Commands and observed results from Tasks 1-6

The exact implemented command set is preserved from the task reports:

```text
py -3.11 -m unittest tests.test_requirements_intake.RequirementsProjectionTests -v
py -3.11 -m unittest tests.test_requirements_intake.RequirementsIntakeTests -v
py -3.11 -m unittest tests.test_requirements_intake.RequirementsImmutabilityTests tests.test_requirements_intake.RequirementsAttachmentTests -v
py -3.11 -m unittest tests.test_requirements_intake.CapabilityBaselineTests -v
py -3.11 -m unittest tests.test_requirements_intake -v
py -3.11 -m tools.superpowers verify
py -3.11 -m tools.dev check
git diff --check
```

Task reports record focused RED/green transitions and later passing suites.
Task 5 reports 52 receiver tests passing with one Windows symlink-privilege
skip and the full gate at 157 tests with four skips. Task 6 reports nine
baseline tests passing and the full gate at 166 tests with four skips. The
reports are review evidence, not a replacement for the Task 7 gate.

## Task 7 handover preparation

Task 7 adds customer-neutral decision, README, intake, onboarding, release
preparation and evidence prose. `RELEASING.md` contains drafts only for the
PR #1 comment and repository-description update.

Task 7 validation:

```text
python -m tools.dev check
```

Result from an isolated Python 3.11 invocation after clearing inherited
`PYTHONPATH` and `PYTHONHOME`:

```text
Superpowers verified: 15 skills, 81 files (offline)
Work IQ: offline configuration valid; live access remains unverified
Work IQ: locked package restore requires approved public Microsoft mirror network access; canonical npmjs integrity comparison remains blocked
Ran 166 tests in 55.508s
OK (skipped=4)
Offline foundation check passed. Live access, skill discovery and human approvals are not verified.
```

The separately executed Superpowers verification also reported `15 skills, 81
files (offline)`. `python -m tools.dev check` therefore passed all repository
links and offline gates represented by the full 166-test run. The four skips
are qualified by the test output and do not establish live discovery or
privileged symlink behaviour.

## Verification boundary

Offline tests do not prove:

- a real customer or live producer package was transferred;
- M365/tenant authentication or live discovery;
- available host selection of `mai-code-2`;
- repository ruleset, owner, description or label state;
- merge, approval or human sign-off;
- PR #1 closure;
- creation or movement of a tag, or publication of a release.

## Unexecuted human actions

None of the following was performed by Task 7: close PR #1; change repository
description or settings; create/move `v0.2.0`; publish a release; merge; approve;
or apply protected labels. [RELEASING.md](../../RELEASING.md) contains the
maintainer checklist and drafts, with separate verification required after
each actual action.
