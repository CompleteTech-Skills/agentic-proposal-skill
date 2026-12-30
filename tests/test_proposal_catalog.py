"""Offline contract tests for the proposal template catalog and renderer."""

from __future__ import annotations

import json
import re
import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "SKILL.md"
DECISION_TABLE = ROOT / "references" / "use-case-decision-table.md"
CATALOG = ROOT / "references" / "proposal-catalog.md"
INDEX = ROOT / "references" / "template-index.json"
CLI = ROOT / "scripts" / "render_proposal.py"


def run_cli(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(CLI), *args],
        cwd=ROOT,
        text=True,
        encoding="utf-8",
        capture_output=True,
        check=False,
    )


def occurrences(pattern: str, text: str) -> list[str]:
    return re.findall(pattern, text, flags=re.MULTILINE | re.DOTALL)


class ProposalCatalogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.index = json.loads(INDEX.read_text(encoding="utf-8"))["templates"]
        cls.ids = [item["id"] for item in cls.index]
        cls.skill_text = SKILL.read_text(encoding="utf-8")
        cls.decision_text = DECISION_TABLE.read_text(encoding="utf-8")
        cls.catalog_text = CATALOG.read_text(encoding="utf-8")

    def test_all_catalog_sources_have_the_same_unique_ids_and_bodies(self) -> None:
        guide = occurrences(r"^- .*?use `([^`]+)`\.", self.skill_text)
        decisions = occurrences(r"^\|.*?\| `([^`]+)` \|", self.decision_text)
        headings = occurrences(r"^### ([a-z0-9-]+)$", self.catalog_text)

        for label, ids in (("selection guide", guide), ("decision table", decisions),
                           ("JSON index", self.ids), ("catalog headings", headings)):
            with self.subTest(source=label):
                self.assertEqual(len(ids), 26, f"{label} should contain 26 choices")
                self.assertEqual(len(ids), len(set(ids)), f"duplicate IDs in {label}")
                self.assertCountEqual(ids, self.ids, f"IDs differ in {label}")

        self.assertEqual(len(headings), len(set(headings)), "duplicate catalog bodies")
        self.assertEqual(len(self.ids), len(set(self.ids)), "duplicate index IDs")

    def test_list_output_is_ordered_tab_separated_and_filters_independently(self) -> None:
        expected = [f"{item['id']}\t{item['stage']}\t{item['type']}" for item in self.index]
        result = run_cli("--list")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(), expected)

        stage_items = [item for item in self.index if item["stage"] == "pilot"]
        stage = run_cli("--stage", "pilot", "--list")
        self.assertEqual(stage.returncode, 0, stage.stderr)
        self.assertEqual(stage.stdout.splitlines(), [
            f"{item['id']}\t{item['stage']}\t{item['type']}" for item in stage_items
        ])

        type_items = [item for item in self.index if item["type"] == "plan"]
        proposal_type = run_cli("--type", "plan", "--list")
        self.assertEqual(proposal_type.returncode, 0, proposal_type.stderr)
        self.assertEqual(proposal_type.stdout.splitlines(), [
            f"{item['id']}\t{item['stage']}\t{item['type']}" for item in type_items
        ])

        both_items = [item for item in self.index
                      if item["stage"] == "pilot" and item["type"] == "proposal"]
        both = run_cli("--stage", "pilot", "--type", "proposal", "--list")
        self.assertEqual(both.returncode, 0, both.stderr)
        self.assertEqual(both.stdout.splitlines(), [
            f"{item['id']}\t{item['stage']}\t{item['type']}" for item in both_items
        ])

        empty = run_cli("--stage", "no-such-stage", "--list")
        self.assertEqual(empty.returncode, 0, empty.stderr)
        self.assertEqual(empty.stdout, "")

    def test_each_indexed_template_renders_only_its_body(self) -> None:
        bodies = occurrences(r"^### ([a-z0-9-]+)\n(.*?)(?=^### |\Z)", self.catalog_text)
        body_by_id = {template_id: body.strip() for template_id, body in bodies}
        for template_id in self.ids:
            with self.subTest(template=template_id):
                self.assertIn(template_id, body_by_id)
                result = run_cli("--template", template_id, "--no-pdf")
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout.strip(), body_by_id[template_id])

    def test_render_substitutions_preserve_unicode_equals_and_unknown_fields(self) -> None:
        values = [
            "client_name=Zoë 東京",
            "workflow=café triage = review",
            "pain=Résumé — café",
        ]
        result = run_cli("--template", "discovery-recap", "--no-pdf",
                         *[part for value in values for part in ("--var", value)])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Client: Zoë 東京", result.stdout)
        self.assertEqual(result.stdout.count("café triage = review"), 2)
        self.assertIn("Résumé — café", result.stdout)
        self.assertIn("Stakeholders and reviewers: {stakeholders}", result.stdout)
        self.assertIn("Constraints: {constraints}", result.stdout)

    def test_unknown_template_and_missing_selection_fail_with_diagnostics(self) -> None:
        unknown = run_cli("--template", "not-a-template", "--no-pdf")
        self.assertNotEqual(unknown.returncode, 0)
        self.assertIn("Unknown template: not-a-template", unknown.stderr)

        missing = run_cli()
        self.assertNotEqual(missing.returncode, 0)
        self.assertIn("provide --list or --template", missing.stderr)


if __name__ == "__main__":
    unittest.main()
