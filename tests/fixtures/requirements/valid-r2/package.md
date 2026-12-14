# Requirements Package RP\-2026\-001 revision 2

- Domain: domain\-service\-operations
- Handover scope: service\-request\-review
- Naming profile: caldova\-software\-factory revision 1
- Status: draft

## Canonical package

```json
{
  "schema": "frontier-requirements-package/1.0",
  "rp_id": "RP-2026-001",
  "revision": 2,
  "supersedes": {
    "rp_id": "RP-2026-001",
    "revision": 1
  },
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
        "rp_revision": 2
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
        "rp_revision": 2
      },
      "coverage": [
        {
          "acceptance": {
            "id": "AC-CAL-17",
            "source": "caldova-prd",
            "source_version": "synthetic-1",
            "rp_id": "RP-2026-001",
            "rp_revision": 2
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
        "rp_revision": 2
      },
      "coverage": []
    }
  ],
  "material_inventory": []
}
```
