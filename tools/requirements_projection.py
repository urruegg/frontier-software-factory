"""Deterministic Markdown projections of Requirements Packages."""
from __future__ import annotations

import json
from typing import Any


_ESCAPED = frozenset(r"\`*_{}[]<>()#+-.!|")


def _inline(value: Any) -> str:
    text = str(value).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return "".join("\\" + char if char in _ESCAPED else char for char in text)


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
        f"{json.dumps(package, ensure_ascii=False, indent=2, allow_nan=False)}\n"
        "```\n"
    )
    return text.encode("utf-8")


def verify(package: dict, raw_markdown: bytes, profile: dict) -> None:
    """Reject Markdown that differs from the exact package projection."""
    if not isinstance(raw_markdown, bytes) or raw_markdown != markdown(package, profile):
        raise ValueError("RP_PROJECTION")
