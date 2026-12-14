"""Compatibility tests for Requirements Package receiver inputs."""
from __future__ import annotations

import copy
from contextlib import redirect_stdout
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from tools import requirements_intake, requirements_projection
from tools import intake


FIXTURES = Path(__file__).parent / "fixtures" / "requirements"


class RequirementsProjectionTests(unittest.TestCase):
    def setUp(self):
        self.record = FIXTURES / "valid-r1"
        self.package = json.loads(
            (self.record / "package.json").read_text(encoding="utf-8")
        )
        self.profile = {
            "schema": "frontier-naming-profile/1.0",
            "profile_id": "caldova-software-factory",
            "revision": 1,
            "display_name_terms": {
                "domain": "Domain",
                "subsystem": "Subsystem",
                "tech_stack": "Tech Stack",
                "feature": "Feature",
                "work_package": "Work Package",
                "requirements_package": "Requirements Package",
                "capability_baseline": "Capability Baseline",
                "coding_agent": "Coding Agent",
                "checker": "Checker",
            },
        }

    def test_exact_projection_matches_golden_bytes(self):
        expected = (self.record / "package.md").read_bytes()
        self.assertEqual(
            requirements_projection.markdown(self.package, self.profile),
            expected,
        )

    def test_verify_rejects_changed_package_as_rp_projection(self):
        changed = copy.deepcopy(self.package)
        changed["handover_scope"] = "service-request-follow-up"
        with self.assertRaisesRegex(
            ValueError,
            r"RP_PROJECTION",
        ):
            requirements_projection.verify(
                changed,
                (self.record / "package.md").read_bytes(),
                self.profile,
            )

    def test_projection_is_independent_of_input_mapping_order(self):
        def reverse_object_keys(value):
            if isinstance(value, dict):
                return {
                    key: reverse_object_keys(item)
                    for key, item in reversed(list(value.items()))
                }
            if isinstance(value, list):
                return [reverse_object_keys(item) for item in value]
            return value

        reordered = reverse_object_keys(self.package)
        self.assertEqual(
            requirements_projection.markdown(reordered, self.profile),
            requirements_projection.markdown(self.package, self.profile),
        )

    def test_projection_uses_utf8_lf_and_exactly_one_final_lf(self):
        projected = requirements_projection.markdown(self.package, self.profile)
        self.assertNotIn(b"\r", projected)
        self.assertTrue(projected.endswith(b"\n"))
        self.assertFalse(projected.endswith(b"\n\n"))
        projected.decode("utf-8")

    def test_projection_uses_profile_display_terms(self):
        profile = copy.deepcopy(self.profile)
        profile["display_name_terms"]["requirements_package"] = "RP Record"
        profile["display_name_terms"]["domain"] = "Business Domain"
        projected = requirements_projection.markdown(self.package, profile)
        self.assertTrue(projected.startswith(b"# RP Record RP\\-2026\\-001"))
        self.assertIn(b"- Business Domain: domain\\-service\\-operations", projected)

    def test_verify_rejects_malformed_utf8_as_rp_projection(self):
        with self.assertRaisesRegex(ValueError, r"RP_PROJECTION"):
            requirements_projection.verify(
                self.package,
                b"\x80",
                self.profile,
            )

    def test_verify_rejects_str_input_as_rp_projection(self):
        with self.assertRaisesRegex(ValueError, r"RP_PROJECTION"):
            requirements_projection.verify(
                self.package,
                (self.record / "package.md").read_text(encoding="utf-8"),
                self.profile,
            )


class RequirementsIntakeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        subprocess.run(
            ["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
             "commit", "--allow-empty", "-qm", "base"],
            cwd=self.root,
            check=True,
        )
        self.record = self.root / "docs" / "intake" / "records" / "RP-2026-001" / "r1"
        shutil.copytree(FIXTURES / "valid-r1", self.record)

    def tearDown(self):
        self.temp.cleanup()

    def write_json(self, relative, value):
        (self.record / relative).write_text(
            json.dumps(value, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

    def rebind_outputs(self, package):
        projection_tests = RequirementsProjectionTests()
        projection_tests.setUp()
        profile = projection_tests.profile
        package_raw = (json.dumps(package, ensure_ascii=False, indent=2) + "\n").encode()
        markdown_raw = requirements_projection.markdown(package, profile)
        (self.record / "package.json").write_bytes(package_raw)
        (self.record / "package.md").write_bytes(markdown_raw)
        receipt = json.loads((self.record / "receipt.json").read_text(encoding="utf-8"))
        for row in receipt["output_inventory"]:
            if row["path"] == "requirements-package.json":
                raw = package_raw
            elif row["path"] == "requirements-package.md":
                raw = markdown_raw
            else:
                raw = (self.record / row["path"]).read_bytes()
            row["sha256"] = hashlib.sha256(raw).hexdigest()
            row["bytes"] = len(raw)
        receipt["output_manifest_sha256"] = hashlib.sha256(
            (json.dumps(receipt["output_inventory"], ensure_ascii=False, indent=2) + "\n").encode()
        ).hexdigest()
        self.write_json("receipt.json", receipt)

    def rebind_material_inventory(self, package):
        receipt = json.loads((self.record / "receipt.json").read_text(encoding="utf-8"))
        receipt["material_inventory"] = sorted(
            package["material_inventory"], key=lambda row: row["path"].encode()
        )
        receipt["output_inventory"] = [
            row for row in receipt["output_inventory"]
            if not row["path"].startswith("attachments/")
        ] + receipt["material_inventory"]
        receipt["output_inventory"].sort(key=lambda row: row["path"].encode())
        self.write_json("receipt.json", receipt)
        self.rebind_outputs(package)

    def validate(self):
        return requirements_intake.validate_record(self.root, self.record, "HEAD")

    def assert_category(self, expected):
        with self.assertRaises(requirements_intake.RequirementsIntakeError) as raised:
            self.validate()
        self.assertEqual(raised.exception.category, expected)

    def test_valid_record_has_met_coverage(self):
        result = self.validate()
        self.assertEqual(result["result"], "valid")
        self.assertEqual(result["category"], None)
        self.assertEqual(result["coverage"][0]["category"], "Met")

    def test_package_change_without_projection_is_rejected(self):
        package_path = self.record / "package.json"
        package = json.loads(package_path.read_text(encoding="utf-8"))
        package["handover_scope"] = "changed-scope"
        self.write_json("package.json", package)
        self.assert_category("RP_PROJECTION")

    def test_output_manifest_mismatch_is_rejected(self):
        receipt = json.loads((self.record / "receipt.json").read_text(encoding="utf-8"))
        receipt["output_manifest_sha256"] = "0" * 64
        self.write_json("receipt.json", receipt)
        self.assert_category("RP_RECEIPT")

    def test_receipt_export_id_must_be_lowercase_identity(self):
        receipt = json.loads((self.record / "receipt.json").read_text(encoding="utf-8"))
        for invalid in ("Caldova-export", "1-caldova", "caldova_export", ""):
            with self.subTest(invalid=invalid):
                receipt["export_id"] = invalid
                self.write_json("receipt.json", receipt)
                self.assert_category("RP_RECEIPT")

    def test_receipt_created_at_must_be_semantic_rfc3339(self):
        receipt = json.loads((self.record / "receipt.json").read_text(encoding="utf-8"))
        for invalid in (
            "2026-02-30T12:00:00Z",
            "2026-01-01 12:00:00Z",
            "2026-01-01T12:00:00",
            "2026-01-01T12:00:00+24:00",
        ):
            with self.subTest(invalid=invalid):
                receipt["created_at"] = invalid
                self.write_json("receipt.json", receipt)
                self.assert_category("RP_RECEIPT")

    def test_record_path_must_match_package_rp_id_and_revision(self):
        wrong = self.record.parent / "r2"
        shutil.copytree(self.record, wrong)
        with self.assertRaises(requirements_intake.RequirementsIntakeError) as raised:
            requirements_intake.validate_record(self.root, wrong, "HEAD")
        self.assertEqual(raised.exception.category, "RP_REFERENCE")

        outside_layout = self.root / "temporary-record"
        shutil.copytree(self.record, outside_layout)
        with self.assertRaises(requirements_intake.RequirementsIntakeError) as raised:
            requirements_intake.validate_record(self.root, outside_layout, "HEAD")
        self.assertEqual(raised.exception.category, "RP_REFERENCE")

    def test_attachment_hash_mismatch_is_rejected(self):
        (self.record / "attachments" / "service-review.html").write_text(
            "<section>changed</section>\n", encoding="utf-8"
        )
        self.assert_category("RP_INVENTORY")

    def test_material_path_must_start_with_attachments(self):
        package = json.loads((self.record / "package.json").read_text(encoding="utf-8"))
        old = package["material_inventory"][0]["path"]
        new = "service-review.html"
        package["material_inventory"][0]["path"] = new
        (self.record / new).write_bytes((self.record / old).read_bytes())
        self.write_json("package.json", package)
        self.rebind_material_inventory(package)
        self.assert_category("RP_ATTACHMENT")

    def test_material_path_cannot_replace_generated_output(self):
        for reserved in ("requirements-package.json", "requirements-package.md"):
            with self.subTest(reserved=reserved):
                shutil.rmtree(self.record)
                shutil.copytree(FIXTURES / "valid-r1", self.record)
                package = json.loads(
                    (self.record / "package.json").read_text(encoding="utf-8")
                )
                package["material_inventory"][0]["path"] = reserved
                self.write_json("package.json", package)
                (self.record / reserved).write_bytes(
                    (self.record / "attachments" / "service-review.html").read_bytes()
                )
                self.rebind_material_inventory(package)
                self.assert_category("RP_ATTACHMENT")

    def test_duplicate_material_paths_are_rejected(self):
        package = json.loads((self.record / "package.json").read_text(encoding="utf-8"))
        package["material_inventory"].append(
            copy.deepcopy(package["material_inventory"][0])
        )
        self.write_json("package.json", package)
        self.rebind_material_inventory(package)
        self.assert_category("RP_ATTACHMENT")

    def test_case_only_material_path_collision_is_rejected(self):
        package = json.loads((self.record / "package.json").read_text(encoding="utf-8"))
        authored = copy.deepcopy(package["material_inventory"][0])
        original = (self.record / authored["path"]).read_bytes()
        collision_path = "attachments/Service-Review.html"
        colliding = copy.deepcopy(authored)
        colliding["path"] = collision_path
        package["material_inventory"].append(colliding)
        (self.record / collision_path).write_bytes(original)
        self.rebind_material_inventory(package)

        self.assert_category("RP_ATTACHMENT")
        self.assertEqual(
            json.loads((self.record / "package.json").read_text(encoding="utf-8"))
            ["material_inventory"][1]["path"],
            collision_path,
        )

    def test_unicode_normalisation_material_path_collision_is_rejected(self):
        package = json.loads((self.record / "package.json").read_text(encoding="utf-8"))
        original = package["material_inventory"][0]
        original_path = "attachments/caf\u00e9.html"
        original["path"] = original_path
        raw = (self.record / "attachments" / "service-review.html").read_bytes()
        (self.record / original_path).write_bytes(raw)
        collision_path = "attachments/cafe\u0301.html"
        colliding = copy.deepcopy(original)
        colliding["path"] = collision_path
        package["material_inventory"].append(colliding)
        (self.record / collision_path).write_bytes(raw)
        self.rebind_material_inventory(package)

        self.assert_category("RP_ATTACHMENT")
        self.assertEqual(
            json.loads((self.record / "package.json").read_text(encoding="utf-8"))
            ["material_inventory"][1]["path"],
            collision_path,
        )

    def test_missing_primary_is_a_coverage_failure_with_report(self):
        package_path = self.record / "package.json"
        package = json.loads(package_path.read_text(encoding="utf-8"))
        package["work_packages"][0]["coverage"] = []
        self.write_json("package.json", package)
        self.rebind_outputs(package)
        self.assert_category("RP_COVERAGE")
        with self.assertRaises(requirements_intake.RequirementsIntakeError) as raised:
            self.validate()
        self.assertEqual(raised.exception.report["coverage"][0]["category"], "Gap")

    def test_duplicate_json_keys_are_rejected(self):
        raw = (self.record / "package.json").read_text(encoding="utf-8")
        (self.record / "package.json").write_text(
            raw.replace('"revision": 1,', '"revision": 1, "revision": 1,', 1),
            encoding="utf-8",
        )
        self.assert_category("RP_SCHEMA")

    def test_unknown_package_field_is_rejected(self):
        package = json.loads((self.record / "package.json").read_text(encoding="utf-8"))
        package["unknown"] = True
        self.write_json("package.json", package)
        self.assert_category("RP_SCHEMA")

    def test_valid_r2_supersedes_committed_r1(self):
        subprocess.run(["git", "add", "."], cwd=self.root, check=True)
        subprocess.run(
            ["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
             "commit", "-qm", "r1"],
            cwd=self.root,
            check=True,
        )
        self.record = (
            self.root / "docs" / "intake" / "records" / "RP-2026-001" / "r2"
        )
        shutil.copytree(FIXTURES / "valid-r2", self.record)
        result = self.validate()
        self.assertEqual(result["revision"], 2)
        self.assertEqual(result["result"], "valid")

    def test_same_rp_scope_change_is_rejected(self):
        subprocess.run(["git", "add", "."], cwd=self.root, check=True)
        subprocess.run(
            ["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
             "commit", "-qm", "r1"],
            cwd=self.root,
            check=True,
        )
        self.record = (
            self.root / "docs" / "intake" / "records" / "RP-2026-001" / "r2"
        )
        shutil.copytree(FIXTURES / "valid-r2", self.record)
        package = json.loads((self.record / "package.json").read_text(encoding="utf-8"))
        package["handover_scope"] = "changed-scope"
        self.write_json("package.json", package)
        self.rebind_outputs(package)
        self.assert_category("RP_SUPERSESSION")

    def test_unknown_unqualified_reference_is_rejected(self):
        package = json.loads((self.record / "package.json").read_text(encoding="utf-8"))
        package["work_packages"][0]["subsystem"]["id"] = "missing-subsystem"
        self.write_json("package.json", package)
        self.rebind_outputs(package)
        self.assert_category("RP_REFERENCE")

    def test_absent_qualified_revision_is_rejected(self):
        package = json.loads((self.record / "package.json").read_text(encoding="utf-8"))
        package["work_packages"][0]["subsystem"]["rp_revision"] = 99
        self.write_json("package.json", package)
        self.rebind_outputs(package)
        self.assert_category("RP_REFERENCE")

    def test_qualified_reference_requires_exactly_one_matching_entity(self):
        mutations = (
            ("feature", lambda package: package["features"].append(
                copy.deepcopy(package["features"][0])
            )),
            ("acceptance", lambda package: package["acceptance"].append(
                copy.deepcopy(package["acceptance"][0])
            )),
            ("subsystem", lambda package: package["subsystems"].append(
                copy.deepcopy(package["subsystems"][0])
            )),
            ("work-package", lambda package: (
                package["work_packages"].append(
                    copy.deepcopy(package["work_packages"][0])
                ),
                package["work_packages"][1].update({
                    "dependencies": [{
                        "id": package["work_packages"][0]["id"],
                        "source": package["work_packages"][0]["source"],
                        "source_version":
                            package["work_packages"][0]["source_version"],
                        "rp_id": package["rp_id"],
                        "rp_revision": package["revision"],
                    }]
                }),
            )),
        )
        for kind, mutate in mutations:
            with self.subTest(kind=kind):
                shutil.rmtree(self.record)
                shutil.copytree(FIXTURES / "valid-r1", self.record)
                package = json.loads(
                    (self.record / "package.json").read_text(encoding="utf-8")
                )
                mutate(package)
                self.write_json("package.json", package)
                self.rebind_outputs(package)
                self.assert_category("RP_REFERENCE")

    def test_unqualified_reference_ambiguous_within_revision_is_rejected(self):
        package = json.loads((self.record / "package.json").read_text(encoding="utf-8"))
        package["subsystems"].append(copy.deepcopy(package["subsystems"][0]))
        package["work_packages"][0]["subsystem"].pop("rp_id")
        package["work_packages"][0]["subsystem"].pop("rp_revision")
        package["work_packages"][1]["subsystem"].pop("rp_id")
        package["work_packages"][1]["subsystem"].pop("rp_revision")
        self.write_json("package.json", package)
        self.rebind_outputs(package)
        self.assert_category("RP_REFERENCE")

    def test_unqualified_reference_ambiguous_across_revisions_is_rejected(self):
        subprocess.run(["git", "add", "."], cwd=self.root, check=True)
        subprocess.run(
            ["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
             "commit", "-qm", "r1"],
            cwd=self.root,
            check=True,
        )
        self.record = (
            self.root / "docs" / "intake" / "records" / "RP-2026-001" / "r2"
        )
        shutil.copytree(FIXTURES / "valid-r2", self.record)
        package = json.loads((self.record / "package.json").read_text(encoding="utf-8"))
        package["work_packages"][0]["subsystem"].pop("rp_id")
        package["work_packages"][0]["subsystem"].pop("rp_revision")
        self.write_json("package.json", package)
        self.rebind_outputs(package)
        self.assert_category("RP_REFERENCE")

    def test_multiple_primary_is_a_coverage_failure(self):
        package = json.loads((self.record / "package.json").read_text(encoding="utf-8"))
        package["work_packages"][1]["coverage"] = copy.deepcopy(
            package["work_packages"][0]["coverage"]
        )
        self.write_json("package.json", package)
        self.rebind_outputs(package)
        self.assert_category("RP_COVERAGE")

    def test_signoff_is_bound_to_revision_and_inventory(self):
        package = json.loads((self.record / "package.json").read_text(encoding="utf-8"))
        inventory = json.dumps(
            sorted(package["material_inventory"], key=lambda row: row["path"].encode()),
            ensure_ascii=False,
            indent=2,
        ) + "\n"
        package["business_signoff"] = {
            "role": "Business Owner",
            "date": "2026-12-11T12:00:00Z",
            "disposition": "rejected",
            "evidence": "synthetic-review",
            "rp_id": package["rp_id"],
            "rp_revision": 1,
            "scope": package["handover_scope"],
            "material_inventory_sha256": hashlib.sha256(inventory.encode()).hexdigest(),
        }
        self.write_json("package.json", package)
        self.rebind_outputs(package)
        self.assertEqual(self.validate()["result"], "valid")
        package["business_signoff"]["rp_revision"] = 99
        self.write_json("package.json", package)
        self.rebind_outputs(package)
        self.assert_category("RP_SIGNOFF")

    def test_requirements_package_cli_returns_json(self):
        output = io.StringIO()
        with redirect_stdout(output):
            status = intake.main([
                "requirements-package",
                str(self.record),
                "--root",
                str(self.root),
                "--base-ref",
                "HEAD",
            ])
        self.assertEqual(status, 0)
        self.assertEqual(json.loads(output.getvalue())["result"], "valid")


class CapabilityBaselineTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        shutil.copytree(FIXTURES / "valid-r1", self.root / "record")
        self.package_path = self.root / "record" / "package.json"
        self.baseline_path = self.root / "baseline.json"
        shutil.copy(FIXTURES / "valid-baseline.json", self.baseline_path)
        self.baseline = json.loads(
            self.baseline_path.read_text(encoding="utf-8")
        )
        self.package = json.loads(
            self.package_path.read_text(encoding="utf-8")
        )

    def tearDown(self):
        self.temp.cleanup()

    def write_baseline(self, value):
        self.baseline_path.write_text(
            json.dumps(value, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

    def write_package(self, value):
        self.package_path.write_text(
            json.dumps(value, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

    def validate(self):
        return requirements_intake.validate_baseline(
            self.root, self.baseline_path, self.package_path
        )

    def assert_category(self, expected):
        with self.assertRaises(requirements_intake.RequirementsIntakeError) as raised:
            self.validate()
        self.assertEqual(raised.exception.category, expected)

    def test_valid_lower_token_baseline_binds_authored_package_ids(self):
        self.assertEqual(
            self.validate(),
            {
                "baseline_id": "baseline-caldova-service-portal-1",
                "rp_id": "RP-2026-001",
                "revision": 1,
                "records": 1,
                "result": "valid",
                "category": None,
            },
        )

    def test_uppercase_package_ids_resolve_by_exact_case_insensitive_identity(self):
        self.package["work_packages"][0]["id"] = "wp-cal-1"
        self.write_package(self.package)
        self.assertEqual(self.validate()["result"], "valid")

    def test_rp_revision_mismatch_is_reference_error(self):
        self.baseline["records"][0]["rp_revision"] = 2
        self.write_baseline(self.baseline)
        self.assert_category("CB_REFERENCE")

    def test_unknown_subsystem_is_reference_error(self):
        self.baseline["records"][0]["subsystem_id"] = "subsystem-unknown"
        self.write_baseline(self.baseline)
        self.assert_category("CB_REFERENCE")

    def test_unknown_work_package_is_reference_error(self):
        self.baseline["records"][0]["wp_id"] = "wp-cal-unknown"
        self.write_baseline(self.baseline)
        self.assert_category("CB_REFERENCE")

    def test_case_collision_is_rejected(self):
        duplicate = copy.deepcopy(self.package["work_packages"][0])
        duplicate["id"] = "wp-cal-1"
        self.package["work_packages"].append(duplicate)
        self.write_package(self.package)
        self.assert_category("CB_CASE_COLLISION")

    def test_subsystem_case_collision_is_rejected(self):
        duplicate = copy.deepcopy(self.package["subsystems"][0])
        duplicate["id"] = duplicate["id"].upper()
        self.package["subsystems"].append(duplicate)
        self.write_package(self.package)
        self.assert_category("CB_CASE_COLLISION")

    def test_completed_record_requires_evidence(self):
        self.baseline["records"][0]["evidence"] = []
        self.write_baseline(self.baseline)
        self.assert_category("CB_EVIDENCE")

    def test_baseline_schema_errors_are_category_cb_schema(self):
        self.baseline["records"][0]["unexpected"] = True
        self.write_baseline(self.baseline)
        self.assert_category("CB_SCHEMA")

    def test_capability_baseline_cli_returns_json(self):
        output = io.StringIO()
        with redirect_stdout(output):
            status = intake.main([
                "capability-baseline",
                str(self.baseline_path),
                "--root",
                str(self.root),
                "--package",
                str(self.package_path),
            ])
        self.assertEqual(status, 0)
        self.assertEqual(json.loads(output.getvalue())["result"], "valid")


class RequirementsSafetyTestCase(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        subprocess.run(
            ["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
             "commit", "--allow-empty", "-qm", "base"],
            cwd=self.root,
            check=True,
        )
        self.record = self.root / "docs" / "intake" / "records" / "RP-2026-001" / "r1"
        shutil.copytree(FIXTURES / "valid-r1", self.record)

    def tearDown(self):
        self.temp.cleanup()

    def write_json(self, relative, value):
        (self.record / relative).write_text(
            json.dumps(value, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

    def rebind_material_inventory(self, package):
        receipt = json.loads((self.record / "receipt.json").read_text(encoding="utf-8"))
        receipt["material_inventory"] = sorted(
            package["material_inventory"], key=lambda row: row["path"].encode()
        )
        generated = {
            "requirements-package.json": (
                (json.dumps(package, ensure_ascii=False, indent=2) + "\n").encode()
            ),
            "requirements-package.md": requirements_projection.markdown(
                package,
                self.profile,
            ),
        }
        for row in receipt["material_inventory"]:
            generated[row["path"]] = (self.record / row["path"]).read_bytes()
        receipt["output_inventory"] = [
            row for row in receipt["output_inventory"]
            if not row["path"].startswith("attachments/")
        ] + receipt["material_inventory"]
        for row in receipt["output_inventory"]:
            row["sha256"] = hashlib.sha256(generated[row["path"]]).hexdigest()
            row["bytes"] = len(generated[row["path"]])
        receipt["output_inventory"].sort(key=lambda row: row["path"].encode())
        receipt["output_manifest_sha256"] = hashlib.sha256(
            (json.dumps(receipt["output_inventory"], ensure_ascii=False, indent=2) + "\n").encode()
        ).hexdigest()
        (self.record / "package.json").write_bytes(
            generated["requirements-package.json"]
        )
        (self.record / "package.md").write_bytes(
            generated["requirements-package.md"]
        )
        self.write_json("receipt.json", receipt)

    @property
    def profile(self):
        tests = RequirementsProjectionTests()
        tests.setUp()
        return tests.profile

    def validate(self):
        return requirements_intake.validate_record(self.root, self.record, "HEAD")

    def assert_category(self, expected):
        with self.assertRaises(requirements_intake.RequirementsIntakeError) as raised:
            self.validate()
        self.assertEqual(raised.exception.category, expected)


class RequirementsImmutabilityTests(RequirementsSafetyTestCase):
    def setUp(self):
        super().setUp()
        subprocess.run(["git", "add", "."], cwd=self.root, check=True)
        subprocess.run(
            ["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
             "commit", "-qm", "r1"],
            cwd=self.root,
            check=True,
        )
        self.base_ref = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=self.root,
            check=True,
            stdout=subprocess.PIPE,
        ).stdout.decode().strip()
        self.r2 = self.root / "docs" / "intake" / "records" / "RP-2026-001" / "r2"
        shutil.copytree(FIXTURES / "valid-r2", self.r2)

    def check_immutable(self, base_ref=None):
        requirements_intake.check_immutable_records(
            self.root, self.base_ref if base_ref is None else base_ref, self.r2
        )

    def test_untouched_existing_revision_plus_new_revision_passes(self):
        self.check_immutable()

    def test_existing_revision_byte_change_is_rejected(self):
        (self.record / "package.md").write_bytes(
            (self.record / "package.md").read_bytes() + b"\n"
        )
        with self.assertRaisesRegex(
            requirements_intake.RequirementsIntakeError, r"RP_IMMUTABLE"
        ):
            self.check_immutable()

    def test_existing_revision_deletion_is_rejected(self):
        shutil.rmtree(self.record)
        with self.assertRaisesRegex(
            requirements_intake.RequirementsIntakeError, r"RP_IMMUTABLE"
        ):
            self.check_immutable()

    def test_existing_revision_replacement_is_rejected(self):
        shutil.rmtree(self.record)
        shutil.copytree(FIXTURES / "valid-r1", self.record)
        (self.record / "package.json").write_bytes(
            (self.record / "package.json").read_bytes().replace(
                b"service-request-review", b"service-request-change"
            )
        )
        with self.assertRaisesRegex(
            requirements_intake.RequirementsIntakeError, r"RP_IMMUTABLE"
        ):
            self.check_immutable()

    def test_untracked_file_beneath_existing_revision_is_rejected(self):
        (self.record / "unexpected.txt").write_text("extra", encoding="utf-8")
        with self.assertRaisesRegex(
            requirements_intake.RequirementsIntakeError, r"RP_IMMUTABLE"
        ):
            self.check_immutable()

    def test_moving_existing_revision_path_is_rejected_without_rename_detection(self):
        moved = self.record.with_name("r1-moved")
        self.record.rename(moved)
        with self.assertRaisesRegex(
            requirements_intake.RequirementsIntakeError, r"RP_IMMUTABLE"
        ):
            self.check_immutable()

    def test_missing_or_invalid_base_ref_is_explicit(self):
        for base_ref in ("does-not-exist", "", "--help"):
            with self.subTest(base_ref=base_ref):
                with self.assertRaisesRegex(
                    requirements_intake.RequirementsIntakeError,
                    r"RP_IMMUTABLE",
                ):
                    self.check_immutable(base_ref)


class RequirementsAttachmentTests(RequirementsSafetyTestCase):
    def set_attachment(self, relative, raw):
        path = self.record / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
        package = json.loads((self.record / "package.json").read_text(encoding="utf-8"))
        row = package["material_inventory"][0]
        row["path"] = relative
        row["sha256"] = hashlib.sha256(raw).hexdigest()
        row["bytes"] = len(raw)
        self.write_json("package.json", package)
        self.rebind_material_inventory(package)

    def assert_attachment_rejected(self, raw=b"<section>safe</section>\n", suffix=".html"):
        self.set_attachment(f"attachments/test{suffix}", raw)
        self.assert_category("RP_ATTACHMENT")

    def test_html_rejects_non_utf8_and_nul(self):
        for raw in (
            b"<section>\x80</section>",
            b"<section>\x00</section>",
        ):
            with self.subTest(raw=raw):
                self.assert_attachment_rejected(raw)

    def test_html_forbidden_tags_match_the_producer_policy(self):
        forbidden = (
            "script", "style", "link", "meta", "img", "iframe", "object", "embed",
            "audio", "video", "source", "track", "form", "input", "button",
        )
        for tag in forbidden:
            with self.subTest(tag=tag):
                self.assert_attachment_rejected(f"<{tag}></{tag}>".encode())

    def test_html_resource_event_and_style_attributes_match_the_producer_policy(self):
        attributes = (
            "action", "background", "cite", "data", "formaction", "href", "poster",
            "src", "srcset", "style", "xlink:href",
        )
        for attribute in attributes:
            with self.subTest(attribute=attribute):
                self.assert_attachment_rejected(
                    f"<section {attribute}='resource'>text</section>".encode()
                )
        self.assert_attachment_rejected(b"<section onclick='run()'>text</section>")

    def test_html_rejects_declarations(self):
        for raw in (
            b"<!DOCTYPE html><section>text</section>",
            b"<![CDATA[text]]><section>text</section>",
        ):
            with self.subTest(raw=raw):
                self.assert_attachment_rejected(raw)

    def test_html_rejects_malformed_nesting_and_unclosed_structure(self):
        for raw in (
            b"<section><p>text</section></p>",
            b"<section><p>text</p>",
            b"</section>",
        ):
            with self.subTest(raw=raw):
                self.assert_attachment_rejected(raw)

    def test_html_rejects_duplicate_or_invalid_ids(self):
        for raw in (
            b"<section id='same'></section><p id='same'></p>",
            b"<section id></section>",
        ):
            with self.subTest(raw=raw):
                self.assert_attachment_rejected(raw)

    def test_html_rejects_depth_and_element_count_bounds(self):
        too_deep = (b"<section>" * 65) + (b"</section>" * 65)
        self.assert_attachment_rejected(too_deep)
        too_many = b"<br>" * 20_001
        self.assert_attachment_rejected(too_many)

    def test_html_passive_safe_content(self):
        for raw in (
            b"<section id='safe'><p>text</p><br></section>",
            b"<!-- comment --><section>safe</section>\n",
        ):
            with self.subTest(raw=raw):
                self.set_attachment("attachments/test.html", raw)
                self.assertEqual(self.validate()["result"], "valid")

    def test_html_legacy_active_content_is_rejected(self):
        for raw in (
            b"<script>alert(1)</script>",
            b"<style>body{display:none}</style>",
            b"<form></form>",
            b"<link rel=stylesheet>",
            b"<iframe srcdoc=test></iframe>",
            b"<a href='https://example.invalid'>link</a>",
            b"<img src='data:text/html,test'>",
            b"<section onclick='run()'>text</section>",
            b"<section style='color:red'>text</section>",
        ):
            with self.subTest(raw=raw):
                self.assert_attachment_rejected(raw)

    def test_html_is_only_allowed_for_mockup_inventory_role(self):
        raw = b"<section>safe</section>"
        self.set_attachment("attachments/test.html", raw)
        package = json.loads((self.record / "package.json").read_text(encoding="utf-8"))
        package["material_inventory"][0]["role"] = "other"
        self.rebind_material_inventory(package)
        self.assert_category("RP_ATTACHMENT")

    def test_html_at_one_mib_is_allowed(self):
        prefix, suffix = b"<section>", b"</section>"
        raw = prefix + (b"a" * (1024 * 1024 - len(prefix) - len(suffix))) + suffix
        self.set_attachment("attachments/limit.html", raw)
        self.assertEqual(self.validate()["result"], "valid")

    def test_html_over_one_mib_is_rejected(self):
        self.assert_attachment_rejected(b"a" * (1024 * 1024 + 1))

    def test_json_at_one_mib_is_allowed_and_over_is_rejected(self):
        exact = b'""' + (b" " * (1024 * 1024 - 2))
        self.set_attachment("attachments/limit.json", exact)
        self.assertEqual(self.validate()["result"], "valid")
        self.assert_attachment_rejected(
            exact + b" ",
            suffix=".json",
        )

    def test_ordinary_document_accepts_sixteen_mib_boundary_only(self):
        for size, rejected in (
            (16 * 1024 * 1024, False),
            (16 * 1024 * 1024 + 1, True),
        ):
            with self.subTest(size=size):
                raw = b"a" * size
                if rejected:
                    self.assert_attachment_rejected(raw, suffix=".txt")
                else:
                    self.set_attachment("attachments/limit.txt", raw)
                    self.assertEqual(self.validate()["result"], "valid")

    def test_symlinks_are_rejected_as_attachments(self):
        target = self.record / "attachments" / "target.txt"
        target.write_bytes(b"target")
        link = self.record / "attachments" / "link.txt"
        try:
            os.symlink(target, link)
        except (OSError, NotImplementedError):
            self.skipTest("symlinks are unavailable")
        package = json.loads((self.record / "package.json").read_text(encoding="utf-8"))
        row = package["material_inventory"][0]
        row.update({
            "path": "attachments/link.txt",
            "sha256": hashlib.sha256(b"target").hexdigest(),
            "bytes": 6,
        })
        self.write_json("package.json", package)
        self.rebind_material_inventory(package)
        self.assert_category("RP_ATTACHMENT")

    def test_archive_suffixes_are_rejected(self):
        for suffix in (".zip", ".tar", ".tgz", ".gz", ".7z", ".rar", ".bz2", ".xz", ".whl", ".nupkg"):
            with self.subTest(suffix=suffix):
                self.assert_attachment_rejected(b"archive", suffix=suffix)


if __name__ == "__main__":
    unittest.main()
