# Task 2 report: vendor and lock published schemas

## Status

Implemented the approved Task 2 scope.

## Changed paths

- `docs/intake/schemas/requirements-package.schema.json`
- `docs/intake/schemas/naming-profile.schema.json`
- `docs/intake/schemas/capability-baseline.schema.json`
- `docs/intake/schemas/schemas.lock.json`
- `tools/schema_contracts.py`
- `tests/test_schema_contracts.py`
- `tools/dev.py`
- `tests/test_dev.py`

## Acceptance evidence

- Copied all three schema files from the local Frontier Envisioning `v2.0.0`
  tag and verified their bytes directly with `git show`.
- Added canonical lock loading with duplicate-key rejection, bounded file
  reads, strict row and source binding validation, lowercase SHA-256 checks,
  link rejection, missing-file handling and unknown identity rejection.
- Added schema lock checking to `dev.check` before subprocess checks.
- Added the four vendored files to `REQUIRED_FILES`.
- Confirmed RED before implementation: the schema test module could not import
  `tools.schema_contracts`.

## Verification

- Focused schema and dev tests: 22 tests passed; 1 symlink test skipped because
  the Windows session cannot create symlinks.
- `python -m tools.superpowers verify`: 15 skills and 81 files verified offline.
- `python -m tools.dev check`: 99 tests passed, 3 skipped; offline foundation
  check passed.
- Exact-byte comparison: all three vendored schemas matched the local
  `v2.0.0` tag.

The execution environment exposes an unrelated installed `tools` regular
package ahead of this repository's namespace directory. Verification used an
ignored temporary local package shim so the repository-owned `tools` modules
and installed test dependencies resolved together. No shim was committed.

## Remaining concerns

- Windows did not permit execution of the symlink-creation branch of the link
  rejection test; the implementation checks symlinks and junctions explicitly.
- Independent review remains outstanding and requires human review.

## Round 3 fix evidence

- Made both Python 3.11 fallback-test mocks attribute-safe with
  `mock.patch.object(..., create=True)`, so patch setup itself succeeds where
  `Path.is_junction` does not exist.
- Confirmed RED before the fix on actual Python 3.11.9: both fallback tests
  raised `AttributeError` while entering the mock, before exercising the
  fallback.
- Focused Python 3.11 verification of the two corrected fallback tests:
  `C:\Python311\python.exe -m unittest tests.test_schema_contracts.SchemaContractsTests.test_python_311_fallback_detects_reparse_point tests.test_dev.DevTests.test_python_311_fallback_detects_reparse_point -v`;
  2 tests passed.
- The complete focused Python 3.11 command
  `C:\Python311\python.exe -m unittest tests.test_schema_contracts tests.test_dev -v`
  ran the corrected fallback tests successfully but retained one unrelated
  compatibility error in `tools/intake.py`: `Path.is_junction` is absent on
  Python 3.11 in `test_record_directory_and_baseline_are_checked`; one
  symlink-permission test was skipped.
- Full isolated verification used the temporary, uncommitted local `tools`
  package shim required because an installed `tools` package shadows this
  repository's namespace directory. `python -m tools.superpowers verify`
  reported 15 skills and 81 files; `python -m tools.dev check` passed 105 tests
  with 3 skipped and reported that the offline foundation check passed.
- Independent review remains outstanding and requires human review.

## Round 1 fix evidence

- Added `tools/schema_contracts.py` and `tests/test_schema_contracts.py` to
  `tools/dev.py` `REQUIRED_FILES`; the dev contract test now protects every
  Task 2-created path.
- Tightened schema identity verification: a present `$id` must equal the
  requested identity; otherwise `properties.schema.const` is authoritative.
  Tests cover a removed `$id`, a changed constant and a changed `$id`, and
  rewrite the fixture lock SHA-256 before each identity assertion.
- Guarded `Path.is_junction` calls in the Task 2 code paths for Python 3.11.
- Focused verification:
  `python -m unittest tests.test_schema_contracts tests.test_dev -v`;
  25 tests passed with one Windows symlink-permission skip.
- Full isolated verification: `python -m tools.dev check`; 102 tests passed,
  3 skipped, Superpowers verified 15 skills and 81 files, and the offline
  foundation check passed.
- The unrelated installed `tools` package still required an ignored temporary
  local package shim for isolated repository-module resolution; it was
  removed before commit and is not part of the fix.
- Independent review remains outstanding.

## Round 2 fix evidence

- Implemented a Python 3.11-compatible Windows reparse-point fallback in both
  `tools/schema_contracts.py` and `tools/dev.py`, using `os.lstat` Windows file
  attributes when `Path.is_junction` is unavailable.
- Added mocked reparse-point tests for both call paths.
- Tightened identity validation so every present `$id` and every present
  `properties.schema.const` must independently equal the locked identity; a
  correct `$id` no longer bypasses a wrong constant.
- Focused RED: 3 expected failures for the two Python 3.11 fallbacks and the
  correct-`$id`/wrong-constant case.
- Focused verification:
  `python -m unittest tests.test_schema_contracts tests.test_dev -v`;
  28 tests ran, 27 passed and one symlink-permission test skipped.
- Full isolated verification: `python -m tools.dev check`; 105 tests passed,
  3 skipped, Superpowers verified 15 skills and 81 files, and the offline
  foundation check passed.
- The unrelated installed `tools` package required an ignored temporary local
  package shim for repository-module resolution; it was removed before commit.
- Independent review remains outstanding and requires human review.
