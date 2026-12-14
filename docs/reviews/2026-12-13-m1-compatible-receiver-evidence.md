# M1 compatible receiver implementation evidence

- Date: 2026-12-13
- Status: implementation preparation evidence; human approval, live validation and release outstanding
- Scope: [approved design](../specs/2026-12-13-m1-compatible-receiver-design.md) and [implementation plan](../plans/2026-12-13-m1-compatible-receiver-plan.md)
- Decision: [ADR-0001](../adr/0001-m1-receiver-decisions.md)

## Implemented interfaces

## Durable Task 1-8 commit evidence

| Task | Durable implementation evidence |
| --- | --- |
| 1 | [`67d64d1`][task-1] and policy fixes through [`54038f7`][task-1-fix] |
| 2 | [`b95ec3a`][task-2] and schema fixes through [`e2a06fd`][task-2-fix] |
| 3 | [`71a4c62`][task-3] and [`75b3bc9`][task-3-fix] |
| 4 | [`b6afe34`][task-4] and [`f7a55a1`][task-4-fix] |
| 5 | [`5d6ae4c`][task-5] and safety fix [`99f9877`][task-5-fix] |
| 6 | [`9328394`][task-6] |
| 7 | [`64059b2`][task-7] |
| 8 | [`fe66174`][task-8] and [`61fe2ec`][task-8-fix] |

These commit identifiers, rather than ignored SDD session reports, are the
durable Task 1-8 evidence for this branch.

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

## Task 8 whole-branch verification

Task 8 reran the complete gate from the repository root on 2026-12-13 using
Python 3.11.9. To avoid the host-level `tools` package collision and the
default Python 3.14 selection, the reproducible PowerShell invocation was:

```powershell
Set-Location '<factory worktree root>'
$env:PATH='C:\Python311;' + $env:PATH
Remove-Item Env:PYTHONPATH -ErrorAction SilentlyContinue
Remove-Item Env:PYTHONHOME -ErrorAction SilentlyContinue
Remove-Item Env:PYTHONNOUSERSITE -ErrorAction SilentlyContinue
python -m tools.dev check
```

Exact gate summary:

```text
Superpowers verified: 15 skills, 81 files (offline)
Work IQ: offline configuration valid; live access remains unverified
Work IQ: locked package restore requires approved public Microsoft mirror network access; canonical npmjs integrity comparison remains blocked
Ran 166 tests in 69.823s
OK (skipped=4)
Offline foundation check passed. Live access, skill discovery and human approvals are not verified.
```

The four qualified skips are all host-privilege symlink checks:

- `tests.test_intake.IntakeTests.test_symlink_is_not_followed`:
  symlink creation unavailable on this host;
- `tests.test_requirements_intake.RequirementsAttachmentTests.test_symlinks_are_rejected_as_attachments`:
  symlinks are unavailable;
- `tests.test_schema_contracts.SchemaContractsTests.test_missing_and_linked_schema_files_fail`:
  symlinks unavailable;
- `tests.test_superpowers.SuperpowersTests.test_linked_file_is_not_followed`:
  host does not permit symlinks.

Task 8 also reran the M1 receiver fixtures independently with the same
environment isolation:

```text
python -m unittest tests.test_requirements_intake -v
Ran 61 tests in 53.854s
OK (skipped=1)
```

The suite passed RP projection, valid r1/r2, receipt and inventory binding,
reference and case-collision, coverage, sign-off, immutable-revision, bounded
attachment/HTML and capability-baseline cases. Its one skip is the qualified
attachment-symlink test listed above; the validation of that rejection remains
unexecuted on this Windows host. Git also emitted non-failing CRLF-conversion
warnings while temporary immutability repositories read the committed LF
fixtures.

Task 8 also ran the required whitespace validation from the repository root:

```powershell
git diff --check
```

Exact result: exit code `0` with no output.

## Verification boundary

Offline tests do not prove:

- a real customer or live producer package was transferred;
- M365/tenant authentication or live discovery;
- available host selection of `mai-code-2`;
- repository ruleset, owner, description or label state;
- merge, approval or human sign-off;
- PR #1 closure;
- repository description or other metadata changes;
- application of protected labels;
- creation or movement of a tag, or publication of a release.

## Unexecuted human actions

None of the following was performed: close PR #1; change the repository
description, settings or other metadata; apply protected labels; create or move
`v0.2.0`; publish a release; merge; approve; or record human sign-off. The
maintainer must also obtain an independent Factory Reviewer assessment: the
Task 8 caller prohibited subagent dispatch, so no independent reviewer was run
and this evidence is not review or human approval. [RELEASING.md](../../RELEASING.md)
contains the maintainer checklist and drafts, with separate verification
required after each actual action.

[task-1]: https://github.com/urruegg/frontier-software-factory/commit/67d64d1
[task-1-fix]: https://github.com/urruegg/frontier-software-factory/commit/54038f7
[task-2]: https://github.com/urruegg/frontier-software-factory/commit/b95ec3a
[task-2-fix]: https://github.com/urruegg/frontier-software-factory/commit/e2a06fd
[task-3]: https://github.com/urruegg/frontier-software-factory/commit/71a4c62
[task-3-fix]: https://github.com/urruegg/frontier-software-factory/commit/75b3bc9
[task-4]: https://github.com/urruegg/frontier-software-factory/commit/b6afe34
[task-4-fix]: https://github.com/urruegg/frontier-software-factory/commit/f7a55a1
[task-5]: https://github.com/urruegg/frontier-software-factory/commit/5d6ae4c
[task-5-fix]: https://github.com/urruegg/frontier-software-factory/commit/99f9877
[task-6]: https://github.com/urruegg/frontier-software-factory/commit/9328394
[task-7]: https://github.com/urruegg/frontier-software-factory/commit/64059b2
[task-8]: https://github.com/urruegg/frontier-software-factory/commit/fe66174
[task-8-fix]: https://github.com/urruegg/frontier-software-factory/commit/61fe2ec
