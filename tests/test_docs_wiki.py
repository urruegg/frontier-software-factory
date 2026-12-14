import re
import unittest
from pathlib import Path
from urllib.parse import unquote


ROOT = Path(__file__).resolve().parents[1]
WIKI = ROOT / "docs" / "wiki"
PAGES = (
    "README.md",
    "overview.md",
    "setup.md",
    "handover.md",
    "contracts.md",
    "engineering.md",
    "troubleshooting.md",
)
ACTIVE_READER_PAGES = (
    ROOT / "README.md",
    ROOT / "docs" / "README.md",
    ROOT / "docs" / "engineering" / "onboarding.md",
    ROOT / "docs" / "intake" / "README.md",
)
ACTIVE_HEADINGS = (
    ROOT / "README.md",
    ROOT / "docs" / "README.md",
    ROOT / "docs" / "engineering" / "onboarding.md",
)
METADATA = ("Version", "Date", "Author", "Status", "Scope", "References")
RP_CATEGORIES = (
    "RP_SCHEMA",
    "RP_PROJECTION",
    "RP_RECEIPT",
    "RP_INVENTORY",
    "RP_REFERENCE",
    "RP_SUPERSESSION",
    "RP_COVERAGE",
    "RP_SIGNOFF",
    "RP_IMMUTABLE",
    "RP_ATTACHMENT",
)
CB_CATEGORIES = (
    "CB_SCHEMA",
    "CB_REFERENCE",
    "CB_CASE_COLLISION",
    "CB_EVIDENCE",
)


def read(path):
    return path.read_text(encoding="utf-8")


def existing_wiki_pages():
    return [WIKI / page for page in PAGES if (WIKI / page).is_file()]


def without_legacy_sections(text):
    kept = []
    legacy_level = None
    for line in text.splitlines(keepends=True):
        heading = re.match(r"^(#{1,6})\s+(.+)$", line)
        if heading:
            level = len(heading.group(1))
            if legacy_level is not None and level <= legacy_level:
                legacy_level = None
            if legacy_level is None and "legacy" in heading.group(2).lower():
                legacy_level = level
                continue
        if legacy_level is None:
            kept.append(line)
    return "".join(kept)


def markdown_targets(text):
    for match in re.finditer(r"\[[^\]]+\]\(([^)]+)\)", text):
        target = match.group(1).strip().split()[0].strip("<>")
        if target and not re.match(r"^(?:https?://|mailto:)", target):
            yield unquote(target)


def markdown_headings(text):
    for match in re.finditer(r"(?m)^#{1,6}\s+(.+?)\s*#*\s*$", text):
        yield match.start(), re.sub(r"\s+", " ", match.group(1)).strip()


def heading_anchors(text):
    anchors = set(re.findall(r'(?i)<a\s+id=["\']([^"\']+)["\']\s*></a>', text))
    counts = {}
    for heading in re.findall(r"(?m)^#{1,6}\s+(.+?)\s*$", text):
        anchor = re.sub(r"[^\w\- ]", "", heading.strip().lower(), flags=re.UNICODE)
        anchor = re.sub(r"\s+", "-", anchor)
        count = counts.get(anchor, 0)
        counts[anchor] = count + 1
        anchors.add(anchor if count == 0 else f"{anchor}-{count}")
    return anchors


class DocumentationWikiContractTests(unittest.TestCase):
    def test_exact_wiki_inventory_exists(self):
        actual = sorted(path.name for path in WIKI.glob("*.md")) if WIKI.exists() else []
        self.assertEqual(actual, sorted(PAGES))

    def test_every_wiki_page_has_required_metadata(self):
        for path in (WIKI / page for page in PAGES):
            with self.subTest(page=path.name):
                self.assertTrue(path.is_file(), f"missing wiki page: {path.name}")
                if not path.is_file():
                    continue
                text = read(path)
                for field in METADATA:
                    patterns = (
                        rf"(?mi)^(?:[-*]\s+)?\*{{0,2}}{re.escape(field)}\*{{0,2}}\s*:\s*\S+",
                        rf"(?mi)^\|\s*\*{{0,2}}{re.escape(field)}\*{{0,2}}\s*"
                        r"\|\s*[^|\n]*\S[^|\n]*\s*\|\s*$",
                    )
                    self.assertTrue(
                        any(re.search(pattern, text) for pattern in patterns),
                        f"{path.name} is missing {field} metadata",
                    )

    def test_wiki_navigation_has_readme_link_and_forward_route(self):
        for index, page in enumerate(PAGES):
            path = WIKI / page
            with self.subTest(page=page):
                self.assertTrue(path.is_file(), f"missing wiki page: {page}")
                if not path.is_file():
                    continue
                text = read(path)
                targets = list(markdown_targets(text))
                self.assertTrue(
                    any(target.split("#", 1)[0] == "README.md" for target in targets),
                    f"{page} must link to README.md",
                )
                if index < len(PAGES) - 1:
                    next_matches = list(
                        re.finditer(
                            r"(?mi)^Next:\s+\[[^\]]+\]\(([^)]+)\)\s*$",
                            text,
                        )
                    )
                    self.assertEqual(
                        len(next_matches),
                        1,
                        f"{page} must have exactly one Next: link",
                    )
                    if next_matches:
                        target = unquote(next_matches[0].group(1).strip().split()[0].strip("<>"))
                        self.assertEqual(
                            target,
                            PAGES[index + 1],
                            f"{page} Next: must target the next page in PAGES",
                        )
                else:
                    self.assertNotRegex(text, r"(?mi)^Next:")

    def test_wiki_local_links_and_anchors_resolve(self):
        for source in existing_wiki_pages():
            for target in markdown_targets(read(source)):
                with self.subTest(source=source.name, target=target):
                    path_part, separator, anchor = target.partition("#")
                    destination = source if not path_part else (source.parent / path_part).resolve()
                    self.assertTrue(destination.exists(), f"{source.name} has broken link {target}")
                    if not separator or not destination.is_file() or destination.suffix != ".md":
                        continue
                    self.assertIn(
                        anchor.lower(),
                        heading_anchors(read(destination)),
                        f"{source.name} has broken anchor {target}",
                    )

    def test_reviewer_compatibility_receipt_link_target_exists(self):
        source = ROOT / ".github" / "agents" / "reviewer.agent.md"
        target = "../../docs/templates/evidence.md#frontier-compatibility-receipt"
        self.assertIn(target, list(markdown_targets(read(source))))
        path_part, _, anchor = target.partition("#")
        destination = (source.parent / path_part).resolve()
        self.assertTrue(destination.is_file(), f"reviewer has broken link {target}")
        self.assertIn(
            anchor,
            heading_anchors(read(destination)),
            f"reviewer has broken anchor {target}",
        )

    def test_root_links_the_wiki_and_handover(self):
        text = read(ROOT / "README.md")
        self.assertIn("docs/wiki/README.md", text)
        self.assertIn("docs/wiki/handover.md", text)

    def test_requirements_package_route_precedes_legacy_intake(self):
        headings = list(markdown_headings(read(ROOT / "docs" / "intake" / "README.md")))
        rp = [position for position, title in headings if "requirements package" in title.lower()]
        legacy = [position for position, title in headings if "legacy" in title.lower()]
        self.assertTrue(
            rp,
            "intake page must have a Requirements Package route/section heading",
        )
        self.assertTrue(
            legacy,
            "intake page must have a labelled legacy compatibility heading",
        )
        if rp and legacy:
            self.assertLess(
                min(rp),
                min(legacy),
                "the Requirements Package route heading must precede legacy compatibility",
            )

    def test_active_entry_points_use_exact_factory_heading(self):
        for path in ACTIVE_HEADINGS:
            with self.subTest(path=path.relative_to(ROOT)):
                self.assertRegex(read(path), r"(?m)^#+\s+Frontier Software Factory\s*$")

    def test_active_pages_reject_old_product_name_outside_legacy_sections(self):
        paths = list(ACTIVE_READER_PAGES) + list(existing_wiki_pages())
        for path in paths:
            with self.subTest(path=path.relative_to(ROOT)):
                active = without_legacy_sections(read(path))
                self.assertNotIn("Frontier Agent Factory", active)

    def test_handover_contains_exact_filename_mapping(self):
        path = WIKI / "handover.md"
        self.assertTrue(path.is_file(), "missing wiki handover")
        if not path.is_file():
            return
        text = read(path)
        expected_rows = (
            ("requirements-package.json", "package.json", "Exact bytes"),
            ("requirements-package.md", "package.md", "Exact bytes"),
            ("Producer's caller-named external receipt", "receipt.json", "Exact bytes"),
            ("Each inventoried attachment", "Same relative path below `attachments/`", "Exact bytes"),
        )
        for producer, receiver, rule in expected_rows:
            with self.subTest(producer=producer):
                self.assertRegex(
                    text,
                    rf"(?m)^\|\s*`?{re.escape(producer)}`?\s*\|\s*`?{re.escape(receiver)}`?"
                    rf"\s*\|\s*{re.escape(rule)}\s*\|\s*$",
                )
        self.assertIn("--base-ref", text)
        self.assertIn("requirements-package", text)
        self.assertIn("package.json", text)
        self.assertIn("package.md", text)
        self.assertIn("receipt.json", text)
        self.assertRegex(
            text,
            r"(?m)^  <fresh-export-destination>/\n"
            r"(?s:.+?)^  caldova-export-receipt\.json$",
        )
        self.assertRegex(
            text,
            r"receipt remains outside\s+the producer output directory",
        )
        equality_rows = (
            ("JSON", "package.json"),
            ("Markdown", "package.md"),
            ("Receipt", "receipt.json"),
            ("Attachment", "attachments/operating-context.md"),
        )
        parsed_rows = {}
        for match in re.finditer(
            r"(?m)^\|\s*([^|]+?)\s*\|\s*`([^`]+)`\s*\|\s*"
            r"`([0-9a-f]{64})`\s*\|\s*`([0-9a-f]{64})`\s*\|"
            r"\s*([^|]+?)\s*\|\s*$",
            text,
        ):
            label, receiver, producer_hash, receiver_hash, result = match.groups()
            parsed_rows[label.strip()] = (
                receiver,
                producer_hash,
                receiver_hash,
                result.strip(),
            )
        for label, receiver in equality_rows:
            with self.subTest(hash_equality=label):
                self.assertIn(label, parsed_rows)
                actual_receiver, producer_hash, receiver_hash, result = parsed_rows[label]
                self.assertEqual(actual_receiver, receiver)
                self.assertEqual(producer_hash, receiver_hash)
                self.assertEqual(result, "Equal")

    def test_overview_and_handover_place_external_receipt_outside_output_directory(self):
        for page, receipt in (
            ("overview.md", r"<external-receipt>\.json"),
            ("handover.md", r"caldova-export-receipt\.json"),
        ):
            with self.subTest(page=page):
                text = read(WIKI / page)
                self.assertRegex(
                    text,
                    r"(?m)^<caller-selected-parent>/\n"
                    r"^  <fresh-export-destination>/\n"
                    r"(?s:.+?)"
                    rf"^  {receipt}$",
                )
                self.assertRegex(
                    text,
                    r"(?i)receipt\s+(?:sits|remains)\s+outside\s+"
                    r"the producer output directory",
                )

    def test_troubleshooting_names_every_diagnostic_category(self):
        path = WIKI / "troubleshooting.md"
        self.assertTrue(path.is_file(), "missing wiki troubleshooting page")
        if not path.is_file():
            return
        text = read(path)
        for category in RP_CATEGORIES + CB_CATEGORIES:
            with self.subTest(category=category):
                self.assertIn(category, text)


if __name__ == "__main__":
    unittest.main()
