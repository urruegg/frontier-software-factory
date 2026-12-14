"""Deterministic Markdown projections of Requirements Packages."""
from __future__ import annotations

import json
from typing import Any


_ESCAPED = frozenset(r"\`*_{}[]<>()#+-.!|")
_FIELD_ORDER = (
    "schema",
    "id",
    "source",
    "source_version",
    "rp_id",
    "profile_id",
    "revision",
    "supersedes",
    "domain",
    "handover_scope",
    "naming_profile",
    "features",
    "acceptance",
    "initiatives",
    "subsystems",
    "work_packages",
    "split_links",
    "readiness",
    "material_inventory",
    "business_signoff",
    "initiative",
    "feature",
    "subsystem",
    "coverage",
    "dependencies",
    "role",
    "rp_revision",
    "applicability",
    "kind",
    "reference",
    "direction",
    "reason",
    "target",
    "gap",
    "evidence",
    "mockup",
    "path",
    "element_id",
    "classification",
    "sha256",
    "bytes",
    "mode",
    "date",
    "disposition",
    "scope",
    "material_inventory_sha256",
    "readiness_sha256",
)
_FIELD_RANK = {name: index for index, name in enumerate(_FIELD_ORDER)}
_OBJECT_FIELD_ORDERS = {
    "root": (
        "schema", "rp_id", "revision", "supersedes", "domain", "handover_scope",
        "naming_profile", "features", "acceptance", "initiatives", "subsystems",
        "work_packages", "split_links", "readiness", "material_inventory",
        "business_signoff",
    ),
    "naming_profile": ("profile_id", "revision"),
    "features": ("id", "source", "source_version", "domain", "initiative"),
    "acceptance": (
        "id", "source", "source_version", "feature", "rp_id", "rp_revision",
        "applicability",
    ),
    "work_packages": (
        "id", "source", "source_version", "subsystem", "coverage",
        "dependencies", "supersedes",
    ),
    "coverage": ("acceptance", "role"),
    "split_links": ("source", "target", "direction", "reason"),
    "readiness": ("id", "applicability", "role", "gap", "evidence", "mockup"),
    "mockup": ("path", "element_id", "acceptance"),
    "material_inventory": (
        "path", "role", "classification", "sha256", "bytes", "mode",
    ),
    "business_signoff": (
        "role", "date", "disposition", "evidence", "rp_id", "rp_revision",
        "scope", "material_inventory_sha256", "readiness_sha256",
    ),
}


def _inline(value: Any) -> str:
    text = str(value).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return "".join("\\" + char if char in _ESCAPED else char for char in text)


def _canonicalise(value: Any, object_kind: str = "root") -> Any:
    """Rebuild JSON objects in the receiver's canonical field order."""
    if isinstance(value, dict):
        field_order = {
            name: index
            for index, name in enumerate(_OBJECT_FIELD_ORDERS.get(object_kind, ()))
        }
        ordered_keys = sorted(
            value,
            key=lambda key: (
                field_order.get(key, len(field_order)),
                _FIELD_RANK.get(key, len(_FIELD_RANK)),
                key,
            ),
        )
        return {
            key: _canonicalise(item, key)
            for key, item in ((key, value[key]) for key in ordered_keys)
        }
    if isinstance(value, list):
        return [_canonicalise(item, object_kind) for item in value]
    return value


def markdown(package: dict, profile: dict) -> bytes:
    """Project canonical RP JSON using the naming profile's display terms."""
    terms = profile["display_name_terms"]
    rp = terms["requirements_package"]
    domain = terms["domain"]
    text = (
        f"# {rp} {_inline(package['rp_id'])} "
        f"revision {_inline(package['revision'])}\n\n"
        f"- {domain}: {_inline(package['domain']['id'])}\n"
        f"- Handover scope: {_inline(package['handover_scope'])}\n"
        f"- Naming profile: {_inline(package['naming_profile']['profile_id'])} "
        f"revision {_inline(package['naming_profile']['revision'])}\n"
        f"- Status: {_inline(package.get('business_signoff', {}).get('disposition', 'draft'))}\n\n"
        "## Canonical package\n\n"
        "```json\n"
        f"{json.dumps(_canonicalise(package), ensure_ascii=False, indent=2, allow_nan=False)}\n"
        "```\n"
    )
    return text.encode("utf-8")


def verify(package: dict, raw_markdown: bytes, profile: dict) -> None:
    """Reject Markdown that differs from the exact package projection."""
    if not isinstance(raw_markdown, bytes) or raw_markdown != markdown(package, profile):
        raise ValueError("RP_PROJECTION")
