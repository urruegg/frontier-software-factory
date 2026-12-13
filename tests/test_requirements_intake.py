"""Compatibility tests for Requirements Package receiver inputs."""
from __future__ import annotations

import copy
import json
from pathlib import Path
import unittest

from tools import requirements_projection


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


if __name__ == "__main__":
    unittest.main()
