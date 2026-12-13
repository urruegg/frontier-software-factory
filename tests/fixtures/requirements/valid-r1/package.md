# Requirements Package RP\-2026\-001 revision 1

- Domain: domain\-service\-operations
- Handover scope: service\-request\-review
- Naming profile: caldova\-software\-factory revision 1
- Status: draft

## Canonical package

```json
{
  "schema": "frontier-requirements-package/1.0",
  "rp_id": "RP-2026-001",
  "revision": 1,
  "supersedes": null,
  "domain": {
    "id": "domain-service-operations",
    "source": "caldova-domain-register",
    "source_version": "synthetic-1"
  },
  "handover_scope": "service-request-review",
  "naming_profile": {
    "profile_id": "caldova-software-factory",
    "revision": 1
  },
  "features": [
    {
      "id": "FEAT-CAL-1",
      "source": "caldova-prd",
      "source_version": "synthetic-1",
      "domain": {
        "id": "domain-service-operations",
        "source": "caldova-domain-register",
        "source_version": "synthetic-1"
      }
    }
  ],
  "acceptance": [
    {
      "id": "AC-CAL-17",
      "source": "caldova-prd",
      "source_version": "synthetic-1",
      "feature": {
        "id": "FEAT-CAL-1",
        "source": "caldova-prd",
        "source_version": "synthetic-1",
        "rp_id": "RP-2026-001",
        "rp_revision": 1
      }
    }
  ],
  "subsystems": [
    {
      "id": "subsystem-service-portal",
      "source": "caldova-solution-design",
      "source_version": "synthetic-1"
    }
  ],
  "work_packages": [
    {
      "id": "WP-CAL-1",
      "source": "caldova-planning",
      "source_version": "synthetic-1",
      "subsystem": {
        "id": "subsystem-service-portal",
        "source": "caldova-solution-design",
        "source_version": "synthetic-1",
        "rp_id": "RP-2026-001",
        "rp_revision": 1
      },
      "coverage": [
        {
          "acceptance": {
            "id": "AC-CAL-17",
            "source": "caldova-prd",
            "source_version": "synthetic-1",
            "rp_id": "RP-2026-001",
            "rp_revision": 1
          },
          "role": "PRIMARY"
        }
      ]
    },
    {
      "id": "WP-CAL-2",
      "source": "caldova-planning",
      "source_version": "synthetic-1",
      "subsystem": {
        "id": "subsystem-service-portal",
        "source": "caldova-solution-design",
        "source_version": "synthetic-1",
        "rp_id": "RP-2026-001",
        "rp_revision": 1
      },
      "coverage": []
    }
  ],
  "material_inventory": [
    {
      "path": "attachments/service-review.html",
      "role": "mockup",
      "classification": "synthetic",
      "sha256": "247c558bef541301209bade052c6fa47177f227e59a84e2bba6438c1f206581e",
      "bytes": 64,
      "mode": "0644"
    }
  ]
}
```
