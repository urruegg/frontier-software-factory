import hashlib
import json
import shutil
import stat
import unittest
import uuid
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from tools import schema_contracts


ROOT = Path(__file__).resolve().parents[1]
SCHEMAS = (
    ("frontier-requirements-package/1.0", "requirements-package.schema.json"),
    ("frontier-naming-profile/1.0", "naming-profile.schema.json"),
    ("frontier-capability-baseline/1.0", "capability-baseline.schema.json"),
)


class SchemaContractsTests(unittest.TestCase):
    def setUp(self):
        self.root = ROOT / ".factory-local" / "tests" / uuid.uuid4().hex
        source = ROOT / "docs" / "intake" / "schemas"
        target = self.root / "docs" / "intake" / "schemas"
        target.mkdir(parents=True)
        for path in source.iterdir():
            shutil.copyfile(path, target / path.name)
        self.addCleanup(shutil.rmtree, self.root)

    @property
    def lock_path(self):
        return self.root / "docs" / "intake" / "schemas" / "schemas.lock.json"

    def _lock(self):
        return json.loads(self.lock_path.read_text(encoding="utf-8"))

    def _write_lock(self, data):
        self.lock_path.write_bytes(
            (json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")
        )

    def _rewrite_schema_and_digest(self, identity, data):
        path = self.lock_path.parent / schema_contracts.VENDORED_NAMES[identity]
        content = (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
        path.write_bytes(content)
        lock = self._lock()
        row = next(row for row in lock["schemas"] if row["schema"] == identity)
        row["sha256"] = hashlib.sha256(content).hexdigest()
        self._write_lock(lock)

    def test_valid_lock_and_schema_lookup(self):
        self.assertEqual(schema_contracts.check_lock(self.root), [])
        for identity, _ in SCHEMAS:
            self.assertEqual(schema_contracts.schema(self.root, identity)["properties"]["schema"]["const"], identity)

    def test_changed_schema_hash_fails_without_echoing_content(self):
        path = self.root / "docs" / "intake" / "schemas" / "requirements-package.schema.json"
        path.write_text('{"secret": "do-not-echo"}\n', encoding="utf-8")
        errors = schema_contracts.check_lock(self.root)
        self.assertTrue(any("digest" in error.lower() for error in errors), errors)
        self.assertNotIn("do-not-echo", "\n".join(errors))

    def test_changed_source_tag_fails(self):
        lock = self._lock()
        lock["source_tag"] = "v1.13.0"
        self._write_lock(lock)
        self.assertTrue(any("source_tag" in error for error in schema_contracts.check_lock(self.root)))

    def test_unknown_schema_identity_fails(self):
        with self.assertRaises(schema_contracts.SchemaContractError):
            schema_contracts.schema(self.root, "unknown/schema/1.0")

    def test_unsafe_source_path_fails(self):
        lock = self._lock()
        lock["schemas"][0]["source_path"] = "../requirements-package.schema.json"
        self._write_lock(lock)
        errors = schema_contracts.check_lock(self.root)
        self.assertTrue(any("source_path" in error for error in errors), errors)

    def test_noncanonical_lock_json_fails(self):
        original = self.lock_path.read_text(encoding="utf-8")
        self.lock_path.write_bytes(original.replace("\n", "\n\n", 1).encode("utf-8"))
        errors = schema_contracts.check_lock(self.root)
        self.assertTrue(any("canonical" in error for error in errors), errors)

    def test_missing_schema_id_uses_authoritative_schema_constant(self):
        identity = "frontier-requirements-package/1.0"
        path = self.lock_path.parent / schema_contracts.VENDORED_NAMES[identity]
        data = json.loads(path.read_text(encoding="utf-8"))
        data.pop("$id")
        self._rewrite_schema_and_digest(identity, data)
        self.assertEqual(schema_contracts.schema(self.root, identity)["properties"]["schema"]["const"], identity)

    def test_changed_schema_constant_fails_even_without_id(self):
        identity = "frontier-requirements-package/1.0"
        path = self.lock_path.parent / schema_contracts.VENDORED_NAMES[identity]
        data = json.loads(path.read_text(encoding="utf-8"))
        data.pop("$id")
        data["properties"]["schema"]["const"] = "wrong/identity"
        self._rewrite_schema_and_digest(identity, data)
        with self.assertRaisesRegex(schema_contracts.SchemaContractError, "wrong identity"):
            schema_contracts.schema(self.root, identity)

    def test_changed_schema_id_fails_even_when_constant_matches(self):
        identity = "frontier-requirements-package/1.0"
        path = self.lock_path.parent / schema_contracts.VENDORED_NAMES[identity]
        data = json.loads(path.read_text(encoding="utf-8"))
        data["$id"] = "wrong/identity"
        self._rewrite_schema_and_digest(identity, data)
        with self.assertRaisesRegex(schema_contracts.SchemaContractError, "wrong identity"):
            schema_contracts.schema(self.root, identity)

    def test_changed_schema_constant_fails_even_when_id_matches(self):
        identity = "frontier-requirements-package/1.0"
        path = self.lock_path.parent / schema_contracts.VENDORED_NAMES[identity]
        data = json.loads(path.read_text(encoding="utf-8"))
        data["properties"]["schema"]["const"] = "wrong/identity"
        self._rewrite_schema_and_digest(identity, data)
        with self.assertRaisesRegex(schema_contracts.SchemaContractError, "wrong identity"):
            schema_contracts.schema(self.root, identity)

    def test_python_311_fallback_detects_reparse_point(self):
        result = SimpleNamespace(
            st_file_attributes=stat.FILE_ATTRIBUTE_REPARSE_POINT,
        )
        with (
            mock.patch.object(Path, "is_junction", None, create=True),
            mock.patch.object(schema_contracts.os, "lstat", return_value=result),
        ):
            self.assertTrue(schema_contracts._is_junction(Path("reparse-point")))

    def test_duplicate_lock_keys_and_oversized_files_fail(self):
        lock = self._lock()
        original = self.lock_path.read_text(encoding="utf-8")
        self.lock_path.write_bytes(
            original.replace('"source_tag":', '"source_tag": "duplicate", "source_tag":', 1).encode("utf-8")
        )
        self.assertTrue(any("duplicate" in error for error in schema_contracts.check_lock(self.root)))
        self._write_lock(lock)
        schema = self.root / "docs" / "intake" / "schemas" / "requirements-package.schema.json"
        schema.write_bytes(b" " * (schema_contracts.MAX_JSON_BYTES + 1))
        self.assertTrue(any("size" in error for error in schema_contracts.check_lock(self.root)))

    def test_missing_and_linked_schema_files_fail(self):
        schema = self.root / "docs" / "intake" / "schemas" / "requirements-package.schema.json"
        target = schema.with_name("schema-target.json")
        schema.rename(target)
        self.assertTrue(any("missing" in error for error in schema_contracts.check_lock(self.root)))
        try:
            schema.symlink_to(target.name)
        except OSError as error:
            self.skipTest(f"symlinks unavailable: {error}")
        self.assertTrue(any("link" in error for error in schema_contracts.check_lock(self.root)))

    def test_lock_digest_is_lowercase_sha256(self):
        lock = self._lock()
        for row in lock["schemas"]:
            self.assertRegex(row["sha256"], r"^[0-9a-f]{64}$")
            data = (self.lock_path.parent / schema_contracts.VENDORED_NAMES[row["schema"]]).read_bytes()
            self.assertEqual(row["sha256"], hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    unittest.main()
