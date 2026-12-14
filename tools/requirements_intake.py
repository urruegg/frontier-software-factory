"""Strict, offline validation of a Requirements Package receiver record."""
from __future__ import annotations

import hashlib
from datetime import datetime
from html.parser import HTMLParser
import json
import os
import re
import stat
import subprocess
import unicodedata
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

from . import requirements_projection, schema_contracts


SOURCE_ROOT = Path(__file__).resolve().parents[1]
PACKAGE_IDENTITY = "frontier-requirements-package/1.0"
PROFILE_IDENTITY = "frontier-naming-profile/1.0"
BASELINE_IDENTITY = "frontier-capability-baseline/1.0"
RECEIPT_FIELDS = {
    "schema",
    "export_id",
    "created_at",
    "package_revision",
    "material_inventory",
    "output_inventory",
    "output_manifest_sha256",
    "status",
    "export_validation",
    "receiver_validation",
    "delivery",
}
INVENTORY_FIELDS = {
    "path", "role", "classification", "sha256", "bytes", "mode",
}
ARCHIVES = (".zip", ".tar", ".tgz", ".gz", ".7z", ".rar", ".bz2", ".xz", ".whl", ".nupkg")
ATTACHMENT_SUFFIXES = {
    ".md", ".txt", ".json", ".pdf", ".docx", ".xlsx", ".pptx", ".csv", ".html",
}
RESERVED_OUTPUT_PATHS = {
    "requirements-package.json",
    "requirements-package.md",
}
MAX_JSON = 1024 * 1024
MAX_ATTACHMENT = 16 * 1024 * 1024
FORBIDDEN_HTML_TAGS = {
    "script", "style", "link", "meta", "img", "iframe", "object", "embed",
    "audio", "video", "source", "track", "form", "input", "button",
}
URL_HTML_ATTRIBUTES = {
    "action", "background", "cite", "data", "formaction", "href", "poster",
    "src", "srcset", "style", "xlink:href",
}
VOID_HTML_TAGS = {
    "area", "base", "br", "col", "hr", "img", "link", "meta", "param",
    "source", "track", "wbr",
}


class RequirementsIntakeError(ValueError):
    """A fixed-category RP validation failure."""

    def __init__(self, category: str, detail: str, report=None):
        self.category = category
        self.detail = detail
        self.report = report
        super().__init__(f"{category}: {detail}")


def _fail(category, detail, report=None):
    raise RequirementsIntakeError(category, detail, report)


def _unique_object(pairs):
    value = {}
    for key, item in pairs:
        if key in value:
            raise ValueError(f"duplicate JSON key: {key}")
        value[key] = item
    return value


def _constant(value):
    raise ValueError(f"non-JSON numeric constant: {value}")


def _is_junction(path):
    checker = getattr(path, "is_junction", None)
    if checker is not None:
        return checker()
    try:
        attributes = getattr(os.lstat(path), "st_file_attributes", 0)
    except OSError:
        return False
    return bool(attributes & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400))


def _safe_parts(value):
    if not isinstance(value, str) or len(value) > 260 or "\\" in value:
        _fail("RP_ATTACHMENT", f"unsafe path: {value!r}")
    parts = value.split("/")
    if (
        any(part in ("", ".", "..") for part in parts)
        or any(re.search(r'[<>:"|?*\x00-\x1f]', part) for part in parts)
        or any(part.endswith((" ", ".")) for part in parts)
        or any(re.fullmatch(r"(?i)(con|prn|aux|nul|com[1-9]|lpt[1-9])(?:\..*)?", part) for part in parts)
    ):
        _fail("RP_ATTACHMENT", f"unsafe path: {value!r}")
    return parts


def _portable_path_key(value):
    """Return a comparison key for common case-insensitive, Unicode filesystems."""
    return unicodedata.normalize("NFC", value).casefold()


def _read_regular(root, relative, limit=MAX_JSON, category="RP_SCHEMA"):
    parts = _safe_parts(relative) if "/" in relative or "\\" in relative else [relative]
    path = Path(root)
    for part in parts:
        path /= part
        if path.is_symlink() or _is_junction(path):
            _fail(category, f"path must not be a link: {relative}")
    try:
        with path.open("rb") as stream:
            info = os.fstat(stream.fileno())
            if not stat.S_ISREG(info.st_mode):
                _fail(category, f"not a regular file: {relative}")
            raw = stream.read(limit + 1)
    except OSError as error:
        _fail(category, f"cannot read {relative}: {error.strerror}")
    if len(raw) > limit:
        _fail(category, f"file exceeds size limit: {relative}")
    return raw, stat.S_IMODE(info.st_mode)


def _load_json(root, relative, category):
    if Path(relative).suffix.lower() in ARCHIVES:
        _fail(category, f"archives are not supported: {relative}")
    raw, _ = _read_regular(root, relative, MAX_JSON, category)
    try:
        return json.loads(
            raw.decode("utf-8"),
            object_pairs_hook=_unique_object,
            parse_constant=_constant,
        ), raw
    except (UnicodeDecodeError, json.JSONDecodeError, RecursionError, ValueError) as error:
        _fail(category, f"malformed UTF-8 JSON in {relative}: {error}")


class _PassiveHtmlParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.ids = set()
        self.elements = 0

    def _element(self, tag, attrs):
        self.elements += 1
        if self.elements > 20_000 or tag.casefold() in FORBIDDEN_HTML_TAGS:
            _fail("RP_ATTACHMENT", f"forbidden or excessive HTML element: {tag}")
        for name, value in attrs:
            folded = name.casefold()
            if (
                folded in URL_HTML_ATTRIBUTES
                or folded.startswith("on")
            ):
                _fail("RP_ATTACHMENT", f"active HTML attribute: {name}")
            if folded == "id":
                if not isinstance(value, str) or not value or value in self.ids:
                    _fail("RP_ATTACHMENT", "invalid or duplicate HTML id")
                self.ids.add(value)

    def handle_starttag(self, tag, attrs):
        self._element(tag, attrs)
        if tag.casefold() in VOID_HTML_TAGS:
            return
        self.stack.append(tag.casefold())
        if len(self.stack) > 64:
            _fail("RP_ATTACHMENT", "HTML element nesting exceeds the limit")

    def handle_startendtag(self, tag, attrs):
        self._element(tag, attrs)

    def handle_endtag(self, tag):
        if not self.stack or self.stack[-1] != tag.casefold():
            _fail("RP_ATTACHMENT", f"malformed HTML closing tag: {tag}")
        self.stack.pop()

    def handle_decl(self, _decl):
        _fail("RP_ATTACHMENT", "HTML declarations are not passive")

    def unknown_decl(self, _decl):
        _fail("RP_ATTACHMENT", "HTML declarations are not passive")


def _attachment(record, relative, suffix):
    limit = MAX_JSON if suffix in {".json", ".html"} else MAX_ATTACHMENT
    raw, mode = _read_regular(record, relative, limit, "RP_ATTACHMENT")
    if suffix in {".json", ".html"}:
        try:
            text = raw.decode("utf-8", "strict")
        except UnicodeDecodeError as error:
            _fail("RP_ATTACHMENT", f"attachment is not UTF-8: {relative}: {error}")
        if suffix == ".json":
            try:
                json.loads(text, object_pairs_hook=_unique_object, parse_constant=_constant)
            except (json.JSONDecodeError, RecursionError, ValueError) as error:
                _fail("RP_ATTACHMENT", f"attachment is not valid JSON: {relative}: {error}")
        else:
            if "\x00" in text:
                _fail("RP_ATTACHMENT", "attachment contains a NUL")
            parser = _PassiveHtmlParser()
            try:
                parser.feed(text)
                parser.close()
            except (UnicodeError, ValueError) as error:
                if isinstance(error, RequirementsIntakeError):
                    raise
                _fail("RP_ATTACHMENT", f"attachment is not passive HTML: {relative}")
            if parser.stack:
                _fail("RP_ATTACHMENT", f"attachment has unclosed HTML elements: {relative}")
    return raw, mode


def _schema(root, identity, category="RP_SCHEMA"):
    contract_root = root if (root / "docs" / "intake" / "schemas").is_dir() else SOURCE_ROOT
    try:
        return schema_contracts.schema(contract_root, identity)
    except schema_contracts.SchemaContractError as error:
        _fail(category, str(error))


def _schema_errors(data, schema, category="RP_SCHEMA"):
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    errors = list(validator.iter_errors(data))
    if errors:
        error = errors[0]
        location = ".".join(map(str, error.absolute_path)) or "<root>"
        _fail(category, f"{location}: {error.message.splitlines()[0]}")


def _resolve_ref(schema, ref):
    if not ref.startswith("#/"):
        return {}
    node = schema
    for part in ref[2:].split("/"):
        node = node[part.replace("~1", "/").replace("~0", "~")]
    return node


def _example(schema, root_schema, identity="caldova-software-factory"):
    if "$ref" in schema:
        return _example(_resolve_ref(root_schema, schema["$ref"]), root_schema, identity)
    if "const" in schema:
        return schema["const"]
    if "enum" in schema:
        return schema["enum"][0]
    kind = schema.get("type")
    if isinstance(kind, list):
        kind = next((item for item in kind if item != "null"), kind[0])
    if kind == "object":
        required = schema.get("required", [])
        return {
            key: _example(schema.get("properties", {}).get(key, {}), root_schema, identity)
            for key in required
        }
    if kind == "array":
        prefix = schema.get("prefixItems", [])
        result = [_example(item, root_schema, identity) for item in prefix]
        while len(result) < schema.get("minItems", 0):
            result.append(_example(schema.get("items", {}), root_schema, identity))
        return result
    if kind == "integer":
        return schema.get("minimum", 1)
    if kind == "boolean":
        return False
    if kind == "null":
        return None
    if kind == "string":
        if "pattern" in schema and "profile_id" in schema["pattern"]:
            return identity
        if "pattern" in schema and schema["pattern"].startswith("^[a-z]"):
            return identity
        if schema.get("format") == "date-time":
            return "2026-01-01T00:00:00Z"
        return "text"
    if "oneOf" in schema:
        return _example(schema["oneOf"][0], root_schema, identity)
    return None


def _profile(package, schema):
    profile = _example(schema, schema)
    profile["schema"] = PROFILE_IDENTITY
    profile["profile_id"] = package["naming_profile"]["profile_id"]
    profile["revision"] = package["naming_profile"]["revision"]
    return profile


def _inventory_bytes(rows):
    fields = ("path", "role", "classification", "sha256", "bytes", "mode")
    ordered = sorted(
        ({field: row[field] for field in fields} for row in rows),
        key=lambda row: row["path"].encode("utf-8"),
    )
    return (json.dumps(ordered, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode()


def _digest(raw):
    return hashlib.sha256(raw).hexdigest()


def _mode_ok(mode, expected):
    expected_mode = int(expected, 8)
    if os.name == "nt" and expected_mode == 0o644:
        return mode == 0o666
    return mode == expected_mode


def _receipt(package, package_raw, markdown_raw, record):
    receipt, _ = _load_json(record, "receipt.json", "RP_RECEIPT")
    if (
        not isinstance(receipt, dict)
        or set(receipt) != RECEIPT_FIELDS
        or receipt.get("schema") != "frontier-requirements-export-receipt/1.0"
        or receipt.get("status") != "export-only"
        or receipt.get("export_validation") != "passed"
        or receipt.get("receiver_validation") != "not-performed"
        or receipt.get("delivery") != "not-recorded"
    ):
        _fail("RP_RECEIPT", "receipt fields or statuses do not match the export wire shape")
    if receipt.get("package_revision") != {
        "rp_id": package["rp_id"], "revision": package["revision"]
    }:
        _fail("RP_RECEIPT", "receipt package revision does not match package.json")
    if (
        not isinstance(receipt.get("export_id"), str)
        or not re.fullmatch(r"[a-z][a-z0-9-]*", receipt["export_id"])
    ):
        _fail("RP_RECEIPT", "receipt export_id is invalid")
    created = receipt.get("created_at")
    if not isinstance(created, str) or not re.fullmatch(
        r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})", created
    ):
        _fail("RP_RECEIPT", "receipt created_at is invalid")
    try:
        datetime.fromisoformat(created.replace("Z", "+00:00"))
    except ValueError:
        _fail("RP_RECEIPT", "receipt created_at is invalid")
    for field in ("material_inventory", "output_inventory"):
        rows = receipt.get(field)
        if not isinstance(rows, list) or any(
            not isinstance(row, dict) or set(row) != INVENTORY_FIELDS
            for row in rows
        ):
            _fail("RP_RECEIPT", f"receipt {field} has an invalid shape")
        if rows != sorted(rows, key=lambda row: row["path"].encode("utf-8")):
            _fail("RP_RECEIPT", f"receipt {field} is not in path order")
        for row in rows:
            try:
                mode_ok = row["mode"] == "0644" and int(row["mode"], 8) == 0o644
            except (TypeError, ValueError):
                mode_ok = False
            if (
                not isinstance(row["path"], str)
                or row["path"] in ("", ".", "..")
                or row["role"] not in {
                    "prd", "design", "decision", "readiness", "identity",
                    "blueprint", "value", "mockup", "other",
                }
                or not isinstance(row["sha256"], str)
                or re.fullmatch(r"[0-9a-f]{64}", row["sha256"]) is None
                or type(row["bytes"]) is not int
                or row["bytes"] < 0
                or not mode_ok
            ):
                _fail("RP_RECEIPT", f"receipt {field} contains an invalid inventory row")
    if receipt["material_inventory"] != sorted(
        package["material_inventory"], key=lambda row: row["path"].encode("utf-8")
    ):
        _fail("RP_INVENTORY", "package and receipt material inventories differ")

    generated = {
        "requirements-package.json": ("package.json", package_raw, "other", "generated"),
        "requirements-package.md": ("package.md", markdown_raw, "other", "generated"),
    }
    actual_rows = []
    seen = set()
    material_paths = set()
    for row in package["material_inventory"]:
        relative = row["path"]
        portable_path = _portable_path_key(relative)
        if (
            not relative.startswith("attachments/")
            or relative in RESERVED_OUTPUT_PATHS
            or portable_path in material_paths
        ):
            _fail("RP_ATTACHMENT", f"invalid or duplicate material path: {relative}")
        material_paths.add(portable_path)
        _safe_parts(relative)
        suffix = Path(relative).suffix.lower()
        if suffix in ARCHIVES or suffix not in ATTACHMENT_SUFFIXES:
            _fail("RP_ATTACHMENT", f"unsupported attachment: {relative}")
        if suffix == ".html" and row["role"] != "mockup":
            _fail("RP_ATTACHMENT", "HTML attachments must have inventory role mockup")
        generated[relative] = (relative, None, row["role"], row["classification"])
    for row in receipt["output_inventory"]:
        relative = row["path"]
        if relative in seen or relative not in generated:
            _fail("RP_RECEIPT", f"unexpected or duplicate output path: {relative}")
        seen.add(relative)
        local, raw, role, classification = generated[relative]
        if raw is None:
            raw, mode = _attachment(record, local, Path(local).suffix.lower())
        else:
            _, mode = _read_regular(record, local, MAX_JSON, "RP_INVENTORY")
        if (
            row["role"] != role
            or row["classification"] != classification
            or row["sha256"] != _digest(raw)
            or row["bytes"] != len(raw)
            or not _mode_ok(mode, row["mode"])
        ):
            _fail("RP_INVENTORY", f"output inventory does not match bytes: {relative}")
        actual_rows.append({
            "path": relative,
            "role": role,
            "classification": classification,
            "sha256": _digest(raw),
            "bytes": len(raw),
            "mode": "0644",
        })
    if seen != set(generated):
        _fail("RP_RECEIPT", "receipt output inventory is incomplete")
    if _digest(_inventory_bytes(actual_rows)) != receipt["output_manifest_sha256"]:
        _fail("RP_RECEIPT", "receipt output manifest digest does not match")
    return receipt


def _git(root, arguments, category="RP_REFERENCE"):
    try:
        result = subprocess.run(
            ["git", *arguments],
            cwd=root,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            check=False,
            timeout=20,
        )
    except (OSError, subprocess.TimeoutExpired):
        _fail(category, "Git base-tree operation failed")
    if result.returncode:
        _fail(category, "Git base ref is missing or invalid")
    return result.stdout


def check_immutable_records(root: Path, base_ref: str, record: Path) -> None:
    """Reject changes beneath RP revision directories present in the base tree."""
    root = Path(root).resolve()
    record = Path(record)
    if (
        not isinstance(base_ref, str)
        or not base_ref
        or "\x00" in base_ref
        or base_ref.startswith("-")
    ):
        _fail("RP_IMMUTABLE", "Git base ref is missing or invalid")
    resolved = _git(
        root,
        ["rev-parse", "--verify", "--end-of-options", f"{base_ref}^{{commit}}"],
        "RP_IMMUTABLE",
    ).decode("ascii", "strict").strip()
    if not resolved:
        _fail("RP_IMMUTABLE", "Git base ref is missing or invalid")
    try:
        names = _git(
            root,
            ["ls-tree", "-rz", "--name-only", resolved, "--", "docs/intake/records"],
            "RP_IMMUTABLE",
        ).decode("utf-8", "strict").split("\x00")
        names = [name for name in names if name]
        changed = _git(
            root,
            ["diff", "--name-only", "--no-renames", resolved, "--", "docs/intake/records"],
            "RP_IMMUTABLE",
        ).decode("utf-8", "strict").splitlines()
    except UnicodeDecodeError:
        _fail("RP_IMMUTABLE", "Git base-tree paths are not valid UTF-8")
    revisions = {
        name[:name.rfind("/package.json")]
        for name in names
        if name.endswith("/package.json")
    }
    if any(
        path == revision or path.startswith(f"{revision}/")
        for revision in revisions
        for path in changed
    ):
        _fail("RP_IMMUTABLE", "an existing base-tree RP revision was changed")
    for revision in sorted(revisions):
        base_files = {
            name for name in names
            if name.startswith(f"{revision}/")
        }
        revision_root = root / Path(revision)
        actual_files = set()
        actual_directories = {revision}
        pending = [revision_root] if revision_root.is_dir() else []
        while pending:
            directory = pending.pop()
            try:
                with os.scandir(directory) as entries:
                    for entry in entries:
                        path = Path(entry.path)
                        relative = path.relative_to(root).as_posix()
                        info = entry.stat(follow_symlinks=False)
                        if stat.S_ISLNK(info.st_mode):
                            _fail("RP_IMMUTABLE", "an existing base-tree RP revision contains a link")
                        if stat.S_ISDIR(info.st_mode):
                            actual_directories.add(relative)
                            pending.append(path)
                        elif stat.S_ISREG(info.st_mode):
                            actual_files.add(relative)
                        else:
                            _fail(
                                "RP_IMMUTABLE",
                                "an existing base-tree RP revision has a non-regular entry",
                            )
            except OSError:
                _fail("RP_IMMUTABLE", "cannot enumerate an existing base-tree RP revision")
        expected_directories = {revision}
        for name in base_files:
            parts = name.split("/")[:-1]
            expected_directories.update(
                ancestor
                for index in range(1, len(parts) + 1)
                if (ancestor := "/".join(parts[:index])).startswith(f"{revision}/")
            )
        if actual_files != base_files or actual_directories != expected_directories:
            _fail(
                "RP_IMMUTABLE",
                "an existing base-tree RP revision has extra or missing entries",
            )
        for name in base_files:
            expected = _git(
                root, ["show", f"{resolved}:{name}"], "RP_IMMUTABLE"
            )
            try:
                actual = (root / Path(name)).read_bytes()
            except OSError:
                _fail("RP_IMMUTABLE", "cannot read an existing base-tree RP revision")
            if actual != expected:
                _fail("RP_IMMUTABLE", "an existing base-tree RP revision was changed")
    try:
        record.resolve().relative_to(root)
    except (OSError, ValueError):
        _fail("RP_IMMUTABLE", "record is outside the repository root")


def _base_packages(root, base_ref):
    _git(root, ["rev-parse", "--verify", f"{base_ref}^{{commit}}"])
    try:
        names = _git(
            root,
            ["ls-tree", "-r", "--name-only", base_ref, "--", "docs/intake/records"],
        ).decode("utf-8", "strict").splitlines()
    except UnicodeDecodeError:
        _fail("RP_REFERENCE", "Git base-tree paths are not valid UTF-8")
    values = []
    for name in names:
        if not name.endswith("/package.json"):
            continue
        raw = _git(root, ["show", f"{base_ref}:{name}"])
        try:
            data = json.loads(
                raw.decode("utf-8"),
                object_pairs_hook=_unique_object,
                parse_constant=_constant,
            )
        except (UnicodeDecodeError, json.JSONDecodeError, RecursionError, ValueError):
            _fail("RP_SCHEMA", f"malformed base-tree package: {name}")
        values.append((name, data))
    return values


def _entity_key(reference):
    return (
        reference["id"],
        reference.get("source"),
        reference.get("source_version"),
    )


def _indexes(packages):
    indexes = {
        "feature": {}, "acceptance": {}, "subsystem": {}, "work-package": {},
        "initiative": {},
    }
    for identity, package in packages.items():
        collections = {
            "feature": package.get("features", []),
            "acceptance": package.get("acceptance", []),
            "subsystem": package.get("subsystems", []),
            "work-package": package.get("work_packages", []),
            "initiative": package.get("initiatives", []),
        }
        for kind, rows in collections.items():
            for row in rows:
                key = _entity_key(row)
                indexes[kind].setdefault(key, []).append((identity, row))
    for kind, index in indexes.items():
        folded = {}
        for key, matches in index.items():
            folded.setdefault((key[0].casefold(), key[1], key[2]), set()).add(
                key[0]
            )
        if any(len(spellings) > 1 for spellings in folded.values()):
            _fail("RP_REFERENCE", f"{kind} identities have an ambiguous case collision")
    return indexes


def _resolve(reference, kind, identity, packages, indexes):
    if not isinstance(reference, dict) or not {"id", "source", "source_version"} <= set(reference):
        _fail("RP_REFERENCE", f"malformed {kind} reference")
    qualified = "rp_id" in reference or "rp_revision" in reference
    if qualified and not {"rp_id", "rp_revision"} <= set(reference):
        _fail("RP_REFERENCE", f"partially qualified {kind} reference")
    key = _entity_key(reference)
    matches = indexes[kind].get(key, [])
    if qualified:
        target = (reference["rp_id"], reference["rp_revision"])
        matches = [item for item in matches if item[0] == target]
        if len(matches) != 1 or target not in packages:
            _fail(
                "RP_REFERENCE",
                f"qualified {kind} reference is absent or ambiguous",
            )
    elif len(matches) != 1:
        _fail("RP_REFERENCE", f"unqualified {kind} reference is unknown or ambiguous")
    return matches[0][0], matches[0][1]


def _check_graph_edges(edges):
    visiting, visited = set(), set()

    def visit(node):
        if node in visiting:
            _fail("RP_SUPERSESSION", "WBS dependency or supersession cycle")
        if node in visited:
            return
        visiting.add(node)
        for target in edges.get(node, ()):
            visit(target)
        visiting.remove(node)
        visited.add(node)

    for node in edges:
        visit(node)


def _references(package, packages):
    indexes = _indexes(packages)
    identity = (package["rp_id"], package["revision"])
    dependency_edges, supersession_edges = {}, {}
    for feature in package.get("features", []):
        if feature["domain"] != package["domain"]:
            _fail("RP_REFERENCE", "feature Domain reference is not the package Domain")
    for acceptance in package["acceptance"]:
        _resolve(acceptance["feature"], "feature", identity, packages, indexes)
    for work_package in package["work_packages"]:
        _resolve(work_package["subsystem"], "subsystem", identity, packages, indexes)
        node = (identity, work_package["id"])
        dependencies = set()
        for reference in work_package.get("dependencies", []):
            target_identity, target = _resolve(
                reference, "work-package", identity, packages, indexes
            )
            dependencies.add((target_identity, target["id"]))
        dependency_edges[node] = dependencies
        for edge in work_package["coverage"]:
            _resolve(edge["acceptance"], "acceptance", identity, packages, indexes)
        if work_package.get("supersedes") is not None:
            target_identity, target = _resolve(
                work_package["supersedes"], "work-package", identity, packages, indexes
            )
            supersession_edges.setdefault(node, set()).add((target_identity, target["id"]))
    for link in package.get("split_links", []):
        for endpoint in ("source", "target"):
            typed = link[endpoint]
            _resolve(
                typed["reference"], typed["kind"], identity, packages, indexes
            )
    _check_graph_edges(dependency_edges)
    _check_graph_edges(supersession_edges)


def _same_rp_history(package, packages):
    identity = (package["rp_id"], package["revision"])
    history = sorted(
        (key, value) for key, value in packages.items()
        if key[0] == package["rp_id"]
    )
    prior = [item for item in history if item[0][1] < identity[1]]
    for _, old in prior:
        if old["domain"] != package["domain"]:
            _fail("RP_SUPERSESSION", "Domain changed on the same RP identity")
        if old["handover_scope"] != package["handover_scope"]:
            _fail("RP_SUPERSESSION", "handover scope changed on the same RP identity")
    if package["supersedes"] is None:
        if prior:
            _fail("RP_SUPERSESSION", "new revision must supersede an earlier revision")
    else:
        target = (package["supersedes"]["rp_id"], package["supersedes"]["revision"])
        if (
            target not in packages
            or target == identity
            or target[0] != identity[0]
            or target[1] >= identity[1]
        ):
            _fail("RP_SUPERSESSION", "superseded package revision is absent")
        if prior and target != prior[-1][0]:
            _fail("RP_SUPERSESSION", "revision must supersede the latest prior revision")


def _signoff(package):
    signoff = package.get("business_signoff")
    if signoff is None:
        return
    if (
        signoff["rp_id"] != package["rp_id"]
        or signoff["rp_revision"] != package["revision"]
        or signoff["scope"] != package["handover_scope"]
    ):
        _fail("RP_SIGNOFF", "business sign-off is not bound to this RP revision and scope")
    digest = _digest(_inventory_bytes(package["material_inventory"]))
    if signoff["material_inventory_sha256"] != digest:
        _fail("RP_SIGNOFF", "business sign-off inventory digest does not match")
    if "readiness_sha256" in signoff:
        order = (
            "integration-truth", "dev-per-tech-stack", "service-doubles",
            "synthetic-data", "ci-duration", "preview-affordability",
        )
        by_id = {item["id"]: item for item in package.get("readiness", [])}
        fields = (
            "id", "applicability", "role", "gap", "evidence", "mockup",
        )
        readiness = (json.dumps(
            [
                {field: by_id[item_id][field] for field in fields if field in by_id[item_id]}
                for item_id in order
                if item_id in by_id
            ],
            ensure_ascii=False,
            indent=2,
            allow_nan=False,
        ) + "\n").encode()
        if signoff["readiness_sha256"] != _digest(readiness):
            _fail("RP_SIGNOFF", "business sign-off readiness digest does not match")


def _coverage(package):
    rows = []
    for acceptance in package["acceptance"]:
        primary = []
        for work_package in package["work_packages"]:
            for edge in work_package["coverage"]:
                target = edge["acceptance"]
                if (
                    target["id"] == acceptance["id"]
                    and target["source"] == acceptance["source"]
                    and target["source_version"] == acceptance["source_version"]
                    and target.get("rp_id", package["rp_id"]) == package["rp_id"]
                    and target.get("rp_revision", package["revision"]) == package["revision"]
                    and edge["role"] == "PRIMARY"
                ):
                    primary.append(work_package["id"])
        if acceptance.get("applicability", "selected") == "excluded":
            category = "Not assessed"
        else:
            category = "Met" if len(primary) == 1 else "Gap"
        rows.append({
            "acceptance": acceptance["id"],
            "category": category,
            "primary_references": sorted(primary),
        })
    rows.sort(key=lambda row: row["acceptance"])
    return rows


def _baseline_json(path, label):
    path = Path(path)
    if path.suffix.lower() in ARCHIVES:
        _fail("CB_SCHEMA", f"archives are not supported: {label}")
    value, _ = _load_json(path.parent, path.name, "CB_SCHEMA")
    return value


def _casefold_index(rows, kind):
    index = {}
    for row in rows:
        folded = row["id"].casefold()
        index.setdefault(folded, []).append(row)
    collisions = [key for key, matches in index.items() if len(matches) != 1]
    if collisions:
        _fail(
            "CB_CASE_COLLISION",
            f"{kind} identities have an ambiguous case collision",
        )
    return {key: matches[0] for key, matches in index.items()}


def validate_baseline(root: Path, baseline_path: Path, package_path: Path) -> dict:
    """Validate baseline compatibility without accepting or persisting it."""
    root = Path(root).resolve()
    baseline = _baseline_json(baseline_path, "baseline")
    package = _baseline_json(package_path, "package")
    _schema_errors(
        baseline,
        _schema(root, BASELINE_IDENTITY, "CB_SCHEMA"),
        "CB_SCHEMA",
    )
    _schema_errors(
        package,
        _schema(root, PACKAGE_IDENTITY, "CB_SCHEMA"),
        "CB_SCHEMA",
    )
    subsystems = _casefold_index(package["subsystems"], "Subsystem")
    work_packages = _casefold_index(package["work_packages"], "Work Package")

    for record in baseline["records"]:
        if (
            record["rp_id"].casefold() != package["rp_id"].casefold()
            or record["rp_revision"] != package["revision"]
        ):
            _fail("CB_REFERENCE", "baseline record is not bound to the package revision")

        subsystem = subsystems.get(record["subsystem_id"].casefold())
        if (
            subsystem is None
            or record["subsystem_source"] != subsystem["source"]
            or record["subsystem_source_version"] != subsystem["source_version"]
        ):
            _fail("CB_REFERENCE", "baseline Subsystem is outside the package")

        if record["wp_id"] is not None:
            work_package = work_packages.get(record["wp_id"].casefold())
            if (
                work_package is None
                or record["wp_source"] != work_package["source"]
                or record["wp_source_version"] != work_package["source_version"]
                or work_package["subsystem"]["id"].casefold()
                != record["subsystem_id"].casefold()
                or work_package["subsystem"]["source"]
                != record["subsystem_source"]
                or work_package["subsystem"]["source_version"]
                != record["subsystem_source_version"]
            ):
                _fail("CB_REFERENCE", "baseline Work Package is outside the package")

        if record["status"] == "completed" and not record["evidence"]:
            _fail("CB_EVIDENCE", "completed baseline record requires evidence")

    return {
        "baseline_id": baseline["baseline_id"],
        "rp_id": package["rp_id"],
        "revision": package["revision"],
        "records": len(baseline["records"]),
        "result": "valid",
        "category": None,
    }


def validate_record(root: Path, record: Path, base_ref: str) -> dict:
    """Validate one ordinary RP record against a named Git base tree."""
    root = Path(root).resolve()
    requested_record = Path(record)
    if (
        requested_record.is_symlink()
        or _is_junction(requested_record)
        or requested_record.resolve().is_symlink()
    ):
        _fail("RP_ATTACHMENT", "record directory must not be a link")
    record = requested_record.resolve()
    if (
        not isinstance(base_ref, str)
        or not base_ref
        or "\x00" in base_ref
        or base_ref.startswith("-")
    ):
        _fail("RP_REFERENCE", "base_ref is mandatory")
    try:
        relative_record = record.relative_to(root)
    except ValueError:
        _fail("RP_REFERENCE", "record path is outside the intake records hierarchy")
    if (
        len(relative_record.parts) != 5
        or relative_record.parts[:3] != ("docs", "intake", "records")
        or not re.fullmatch(r"RP-[0-9]{4}-[0-9]{3}", relative_record.parts[3])
        or not re.fullmatch(r"r[1-9][0-9]*", relative_record.parts[4])
    ):
        _fail("RP_REFERENCE", "record path must be docs/intake/records/<rp_id>/r<revision>")
    check_immutable_records(root, base_ref, record)

    package, package_raw = _load_json(record, "package.json", "RP_SCHEMA")
    package_schema = _schema(root, PACKAGE_IDENTITY)
    _schema_errors(package, package_schema)
    expected_record = (
        Path("docs") / "intake" / "records"
        / package["rp_id"] / f"r{package['revision']}"
    )
    try:
        actual_record = record.relative_to(root)
    except ValueError:
        _fail("RP_REFERENCE", "record path does not match the RP identity and revision")
    if actual_record != expected_record:
        _fail("RP_REFERENCE", "record path does not match the RP identity and revision")
    profile_schema = _schema(root, PROFILE_IDENTITY)
    profile = _profile(package, profile_schema)
    _schema_errors(profile, profile_schema)
    markdown_raw, _ = _read_regular(record, "package.md", 1024 * 1024, "RP_PROJECTION")
    try:
        requirements_projection.verify(package, markdown_raw, profile)
    except ValueError:
        _fail("RP_PROJECTION", "package.md is not the exact package projection")
    _receipt(package, package_raw, markdown_raw, record)

    identity = (package["rp_id"], package["revision"])
    packages = {}
    for name, item in _base_packages(root, base_ref):
        _schema_errors(item, package_schema)
        key = (item["rp_id"], item["revision"])
        if key in packages:
            _fail("RP_SUPERSESSION", f"duplicate base-tree RP revision: {name}")
        packages[key] = item
    if identity in packages and packages[identity] != package:
        _fail("RP_IMMUTABLE", "incoming revision already exists in the base tree")
    packages[identity] = package
    _same_rp_history(package, packages)
    _references(package, packages)
    _signoff(package)
    coverage = _coverage(package)
    report = {
        "rp_id": package["rp_id"],
        "revision": package["revision"],
        "coverage": coverage,
        "result": "valid" if all(row["category"] != "Gap" for row in coverage) else "invalid",
        "category": None if all(row["category"] != "Gap" for row in coverage) else "RP_COVERAGE",
    }
    if report["result"] == "invalid":
        _fail("RP_COVERAGE", "one or more acceptance criteria lack exactly one PRIMARY", report)
    return report
