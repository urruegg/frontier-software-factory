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


if __name__ == "__main__":
    unittest.main()
