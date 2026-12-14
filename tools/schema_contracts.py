"""Strict, offline access to vendored Frontier Envisioning schemas."""

import hashlib
import json
import os
import re
import stat
from pathlib import Path


MAX_JSON_BYTES = 1024 * 1024
SOURCE_TAG = "v2.0.0"
SCHEMA_DIRECTORY = ("docs", "intake", "schemas")
CONTRACTS = {
    "frontier-capability-baseline/1.0": {
        "name": "capability-baseline.schema.json",
        "source_path": "plugin/skills/frontier-software-factory/references/capability-baseline.schema.json",
    },
    "frontier-naming-profile/1.0": {
        "name": "naming-profile.schema.json",
        "source_path": "plugin/skills/frontier-agent-identity/kit/config/naming-profile.schema.json",
    },
    "frontier-requirements-package/1.0": {
        "name": "requirements-package.schema.json",
        "source_path": "plugin/skills/frontier-software-factory/references/requirements-package.schema.json",
    },
}
VENDORED_NAMES = {identity: contract["name"] for identity, contract in CONTRACTS.items()}


class SchemaContractError(ValueError):
    """A vendored schema or its lock is unavailable or inconsistent."""


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise SchemaContractError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def _invalid_constant(value):
    raise SchemaContractError(f"non-JSON numeric constant: {value}")


def _is_junction(path):
    checker = getattr(path, "is_junction", None)
    if checker is not None:
        return checker()
    try:
        attributes = getattr(os.lstat(path), "st_file_attributes", 0)
    except OSError:
        return False
    return bool(attributes & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400))


def _regular_bytes(root, relative):
    parts = relative.split("/")
    if (
        not parts
        or any(part in ("", ".", "..") for part in parts)
        or any(re.search(r'[<>:"|?*\x00-\x1f]', part) for part in parts)
    ):
        raise SchemaContractError(f"unsafe schema path: {relative}")
    root = Path(root).resolve()
    path = root
    for part in parts:
        path /= part
        if path.is_symlink() or _is_junction(path):
            raise SchemaContractError(f"schema path must not be a link: {relative}")
    try:
        with path.open("rb") as stream:
            info = os.fstat(stream.fileno())
            if not stat.S_ISREG(info.st_mode):
                raise SchemaContractError(f"schema path is not a regular file: {relative}")
            content = stream.read(MAX_JSON_BYTES + 1)
        if len(content) > MAX_JSON_BYTES:
            raise SchemaContractError(f"schema file exceeds size limit ({MAX_JSON_BYTES} bytes): {relative}")
        return content
    except OSError as error:
        raise SchemaContractError(f"missing or unreadable schema file: {relative}") from error


def _json_bytes(root, relative):
    content = _regular_bytes(root, relative)
    try:
        text = content.decode("utf-8")
        return json.loads(
            text,
            object_pairs_hook=_unique_object,
            parse_constant=_invalid_constant,
        ), text
    except UnicodeDecodeError as error:
        raise SchemaContractError(f"malformed UTF-8 JSON: {relative}") from error
    except (json.JSONDecodeError, RecursionError) as error:
        raise SchemaContractError(f"malformed JSON: {relative}") from error


def _load_lock(root):
    relative = "/".join((*SCHEMA_DIRECTORY, "schemas.lock.json"))
    lock, source = _json_bytes(root, relative)
    if (
        not isinstance(lock, dict)
        or set(lock) != {"source_tag", "schemas"}
        or not isinstance(lock["schemas"], list)
    ):
        raise SchemaContractError("schemas.lock.json has an invalid shape")
    canonical = json.dumps(lock, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    if source != canonical:
        raise SchemaContractError("schemas.lock.json is not canonical JSON")
    if lock["source_tag"] != SOURCE_TAG:
        raise SchemaContractError(f"schema lock source_tag must be {SOURCE_TAG}")
    identities = [row.get("schema") for row in lock["schemas"] if isinstance(row, dict)]
    if identities != sorted(CONTRACTS):
        raise SchemaContractError("schema lock identities must exactly match the published contracts in sorted order")
    for row in lock["schemas"]:
        if not isinstance(row, dict) or set(row) != {"schema", "source_path", "sha256"}:
            raise SchemaContractError("schema lock rows have an invalid shape")
        identity = row["schema"]
        contract = CONTRACTS[identity]
        if row["source_path"] != contract["source_path"]:
            raise SchemaContractError(f"schema source_path is not the approved path for {identity}")
        if not isinstance(row["sha256"], str) or not re.fullmatch(r"[0-9a-f]{64}", row["sha256"]):
            raise SchemaContractError(f"schema sha256 is invalid for {identity}")
    return lock


def _verified_schema(root, identity):
    if identity not in CONTRACTS:
        raise SchemaContractError(f"unknown schema identity: {identity}")
    contract = CONTRACTS[identity]
    lock = _load_lock(root)
    row = next(row for row in lock["schemas"] if row["schema"] == identity)
    relative = "/".join((*SCHEMA_DIRECTORY, contract["name"]))
    content = _regular_bytes(root, relative)
    if hashlib.sha256(content).hexdigest() != row["sha256"]:
        raise SchemaContractError(f"schema digest does not match the lock: {identity}")
    try:
        data = json.loads(
            content.decode("utf-8"),
            object_pairs_hook=_unique_object,
            parse_constant=_invalid_constant,
        )
    except (UnicodeDecodeError, json.JSONDecodeError, RecursionError) as error:
        raise SchemaContractError(f"malformed schema JSON: {relative}") from error
    if not isinstance(data, dict):
        raise SchemaContractError(f"vendored schema has the wrong identity: {identity}")
    properties = data.get("properties")
    schema_property = properties.get("schema") if isinstance(properties, dict) else None
    has_id = "$id" in data
    has_constant = isinstance(schema_property, dict) and "const" in schema_property
    if has_id and data["$id"] != identity:
        raise SchemaContractError(f"vendored schema has the wrong identity: {identity}")
    if has_constant and schema_property["const"] != identity:
        raise SchemaContractError(f"vendored schema has the wrong identity: {identity}")
    if not has_id and not has_constant:
        raise SchemaContractError(f"vendored schema has the wrong identity: {identity}")
    return data


def check_lock(root: Path) -> list[str]:
    """Return bounded diagnostics for the complete vendored schema lock."""
    errors = []
    for identity in sorted(CONTRACTS):
        try:
            _verified_schema(root, identity)
        except SchemaContractError as error:
            errors.append(str(error))
    return list(dict.fromkeys(errors))


def schema(root, identity: str) -> dict:
    """Return a verified schema by contract identity."""
    return _verified_schema(root, identity)
