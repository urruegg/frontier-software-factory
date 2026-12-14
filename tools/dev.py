"""Credential-free foundation checks. This entry point never installs tooling."""

import argparse
import os
import re
import stat
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
REQUIRED_FILES = (
    "README.md", "AGENTS.md", "CONTRIBUTING.md", "SECURITY.md", "LICENSE",
    ".gitignore", ".github/copilot-instructions.md",
    "requirements-dev.txt", "package.json", "package-lock.json", ".vscode/mcp.json",
    "docs/README.md", "docs/intake/README.md", "docs/intake/intake.schema.json",
    "docs/intake/intake.template.json", "docs/engineering/onboarding.md",
    "docs/intake/schemas/requirements-package.schema.json",
    "docs/intake/schemas/naming-profile.schema.json",
    "docs/intake/schemas/capability-baseline.schema.json",
    "docs/intake/schemas/schemas.lock.json",
    "docs/engineering/maintainer-setup.md", "docs/engineering/verification.md",
    "docs/engineering/superpowers.md", "docs/engineering/workiq.md",
    "docs/templates/README.md", "infra/README.md", "solutions/README.md",
    ".github/skills/factory-intake/SKILL.md",
    "tools/dev.py", "tools/intake.py", "tools/schema_contracts.py",
    "tools/superpowers.py", "tools/workiq.py",
    "tests/test_intake.py", "tests/test_schema_contracts.py", "tests/test_dev.py",
)
MAX_DOC_FILES = 1000
MAX_DOC_BYTES = 1024 * 1024
MAX_INTAKES = 128
SUBPROCESS_TIMEOUT = 120


def _path(root, portable):
    return Path(root).joinpath(*portable.split("/"))


def _is_junction(path):
    checker = getattr(path, "is_junction", None)
    if checker is not None:
        return checker()
    try:
        attributes = getattr(os.lstat(path), "st_file_attributes", 0)
    except OSError:
        return False
    return bool(attributes & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400))


def check_structure(root):
    return [
        f"required repository file missing: {relative}"
        for relative in REQUIRED_FILES if not _path(root, relative).is_file()
    ]


def _owned_markdown(root):
    for path in sorted(Path(root).glob("*.md")):
        if not path.is_symlink():
            yield path
    for folder in ("docs", ".github", "infra", "solutions"):
        start = Path(root) / folder
        if not start.is_dir() or start.is_symlink() or _is_junction(start):
            continue
        for directory, directories, files in os.walk(start, followlinks=False):
            current = Path(directory)
            directories[:] = sorted(
                name for name in directories
                if name not in (".git", ".venv", "node_modules", "__pycache__", ".factory-local")
                and not (current / name).is_symlink()
                and not _is_junction(current / name)
                and not (
                    current.relative_to(root).parts[:3] == ("docs", "intake", "records")
                    and name == "artifacts"
                )
            )
            for name in sorted(files):
                path = current / name
                if path.suffix == ".md" and not path.is_symlink():
                    yield path


def _without_code(text):
    lines = []
    fence = None
    for line in text.splitlines():
        match = re.match(r"^\s{0,3}(`{3,}|~{3,})", line)
        if match:
            marker = match.group(1)
            if fence is None:
                fence = marker
            elif marker[0] == fence[0] and len(marker) >= len(fence):
                fence = None
            lines.append("")
        else:
            lines.append("" if fence else line)
    return re.sub(r"(`+).*?\1", "", "\n".join(lines))


def _links(text):
    inline = r"!?\[[^\]\n]*\]\(\s*(?:<([^>\n]+)>|([^\s)]+))(?:\s+[^)\n]*)?\)"
    references = r"^\s{0,3}\[[^\]\n]+\]:\s*(?:<([^>\n]+)>|(\S+))"
    clean = _without_code(text)
    for pattern in (inline, references):
        for match in re.finditer(pattern, clean, re.MULTILINE):
            yield match.group(1) or match.group(2)


def check_links(root):
    root = Path(root).resolve()
    errors = []
    for count, path in enumerate(_owned_markdown(root), start=1):
        relative = path.relative_to(root)
        if count > MAX_DOC_FILES:
            errors.append(f"documentation inventory exceeds limit ({MAX_DOC_FILES})")
            break
        try:
            if path.stat().st_size > MAX_DOC_BYTES:
                errors.append(f"documentation size limit exceeded: {relative}")
                continue
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as error:
            errors.append(f"cannot read documentation {relative}: {error}")
            continue
        for link in _links(text):
            try:
                parsed = urlsplit(link)
            except ValueError:
                errors.append(f"{relative}: malformed link {link!r}")
                continue
            if parsed.scheme or parsed.netloc or not parsed.path:
                continue
            target = unquote(parsed.path).replace("\\", "/")
            resolved = (root if target.startswith("/") else path.parent).joinpath(
                *target.lstrip("/").split("/")
            ).resolve()
            if not resolved.is_relative_to(root):
                errors.append(f"{relative}: link outside repository: {link}")
            elif not resolved.exists():
                errors.append(f"{relative}: broken relative link: {link}")
    return errors


def check_agent_models(root):
    """Require repository-owned custom agents to pin the approved model."""
    root = Path(root)
    agents = root / ".github" / "agents"
    if not agents.is_dir():
        return []
    errors = []
    for path in sorted(agents.glob("*.agent.md")):
        relative = path.relative_to(root)
        if path.is_symlink():
            errors.append(f"{relative}: custom-agent profile must not be a link")
            continue
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except (OSError, UnicodeDecodeError) as error:
            errors.append(f"{relative}: cannot read custom-agent profile: {error}")
            continue
        if not lines or lines[0] != "---":
            errors.append(f"{relative}: missing opening frontmatter delimiter")
            continue
        try:
            closing = lines.index("---", 1)
        except ValueError:
            errors.append(f"{relative}: missing closing frontmatter delimiter")
            continue
        models = [
            line
            for line in lines[1:closing]
            if re.match(r"^\s*model\s*:", line)
        ]
        if len(models) != 1 or models[0] != 'model: "mai-code-2"':
            errors.append(
                f'{relative}: frontmatter must contain exactly '
                f'\'model: "mai-code-2"\''
            )
    return errors


def check_intakes(root):
    from tools.intake import IntakeError, validate_manifest
    from tools.requirements_intake import RequirementsIntakeError, validate_record

    records = Path(root) / "docs" / "intake" / "records"
    if not records.exists():
        return []
    if records.is_symlink() or _is_junction(records):
        return ["intake records directory must not be a link"]
    errors = []
    for count, folder in enumerate(sorted(records.iterdir()), start=1):
        if count > MAX_INTAKES:
            errors.append(f"intake inventory exceeds limit ({MAX_INTAKES})")
            break
        if not folder.is_dir() or folder.is_symlink() or _is_junction(folder):
            errors.append(f"unexpected entry in intake records: {folder.name}")
            continue
        if re.fullmatch(r"RP-[0-9]{4}-[0-9]{3}", folder.name):
            for entry in sorted(folder.iterdir()):
                if (
                    not entry.is_dir()
                    or entry.is_symlink()
                    or _is_junction(entry)
                    or not re.fullmatch(r"r[1-9][0-9]*", entry.name)
                ):
                    errors.append(f"unexpected RP entry: {entry.relative_to(root)}")
                    continue
                try:
                    validate_record(root, entry, "HEAD")
                except RequirementsIntakeError as error:
                    errors.append(
                        f"{entry.relative_to(root)}: {error.category}: {error.detail}"
                    )
            continue
        manifest = folder / "intake.json"
        try:
            from tools.intake import checked_file, load_json

            relative = str(manifest.relative_to(root))
            checked_file(root, relative)
            data = load_json(manifest)
            if not isinstance(data, dict) or data.get("intake_id") != folder.name:
                errors.append(f"{relative}: intake_id must match its record directory")
            errors.extend(f"{relative}: {error}" for error in validate_manifest(manifest, root))
        except IntakeError as error:
            errors.append(str(error))
    return errors


def check_schema_lock(root):
    from tools.schema_contracts import check_lock

    return check_lock(root)


def run_module(root, module, *arguments):
    command = [sys.executable, "-m", module, *arguments]
    try:
        result = subprocess.run(
            command, cwd=root, shell=False, timeout=SUBPROCESS_TIMEOUT, check=False,
        )
    except subprocess.TimeoutExpired:
        return [f"{module} {' '.join(arguments)} timed out after {SUBPROCESS_TIMEOUT}s"]
    except OSError as error:
        return [f"cannot start {module}: {error}"]
    if result.returncode:
        return [f"{module} {' '.join(arguments)} failed with exit code {result.returncode}; see output above"]
    return []


def check(root=ROOT):
    errors = (
        check_structure(root)
        + check_links(root)
        + check_agent_models(root)
        + check_intakes(root)
        + check_schema_lock(root)
    )
    errors.extend(run_module(root, "tools.superpowers", "verify"))
    errors.extend(run_module(root, "tools.workiq", "check-config"))
    errors.extend(run_module(root, "unittest", "discover", "-s", "tests", "-p", "test_*.py"))
    return errors


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("check",))
    parser.parse_args(argv)
    errors = check()
    for error in errors:
        print(f"ERROR: {error}", file=sys.stderr)
    if errors:
        print(f"Foundation check failed ({len(errors)} errors).", file=sys.stderr)
        return 1
    print("Offline foundation check passed. Live access, skill discovery and human approvals are not verified.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
