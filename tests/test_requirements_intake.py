"""Compatibility tests for Requirements Package receiver inputs."""
from __future__ import annotations

import copy
from contextlib import redirect_stdout
import hashlib
import io
import json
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


if __name__ == "__main__":
    unittest.main()
