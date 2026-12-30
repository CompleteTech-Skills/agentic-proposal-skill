"""Tests for the Markdown subset layout helpers in scripts/render_pdf.py."""

from __future__ import annotations

import importlib.util
import re
import tempfile
import unittest
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
RENDER_PDF_PATH = REPO_ROOT / "scripts" / "render_pdf.py"

try:
    from reportlab.lib.pagesizes import LETTER
    from reportlab.lib.units import inch
    from reportlab.platypus import ListFlowable, ListItem, PageBreak, Paragraph, Spacer, Table

    REPORTLAB_AVAILABLE = True
    SKIP_REASON = ""
except ModuleNotFoundError as exc:
    LETTER = None  # type: ignore[assignment]
    inch = 72.0  # type: ignore[assignment]
    ListFlowable = ListItem = PageBreak = Paragraph = Spacer = Table = object  # type: ignore[assignment,misc]
    REPORTLAB_AVAILABLE = False
    SKIP_REASON = f"reportlab is required for Markdown layout and PDF build tests ({exc})"


def _load_render_pdf() -> Any:
    spec = importlib.util.spec_from_file_location("render_pdf_under_test", RENDER_PDF_PATH)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


MIXED_PROPOSAL_MD = """\
# Synthetic Pilot Proposal

## 1. Executive Summary
This synthetic proposal outlines a bounded pilot workflow
with **explicit human review** before any external action.

### Scope Notes
- Capture incoming requests with source metadata.
- Classify requests with **confidence thresholds**.
- Route exceptions to a reviewer queue.

> All external replies remain queued for human approval.
> No production writes happen automatically during the pilot.

| Phase | Deliverable | Gate |
| --- | :---: | ---: |
| Week 1 | Discovery brief | Sponsor sign-off |
| Week 2 | Pilot runbook | **Approval required** |

[PAGE_BREAK]

## Next Steps
Body text resumes after the explicit page break with schedule notes.
"""

ADJACENT_BLOCKS_MD = """\
First wrapped line
second wrapped line.
# Adjacent H1
Lead paragraph line one
lead paragraph line two.
## Adjacent H2
Intro before H3.
### Adjacent H3
Intro before list.
- First bullet
- Second bullet
> First callout line
> second callout line.
| Item | Owner |
| --- | --- |
| Checklist | Ops |
[PAGE_BREAK]
Resumed body after adjacent break.
"""


def _content_flowables(story: list[Any]) -> list[Any]:
    return [item for item in story if not isinstance(item, Spacer)]


def _is_callout(flowable: Any) -> bool:
    return (
        isinstance(flowable, Table)
        and len(flowable._cellvalues) == 1
        and len(flowable._cellvalues[0]) == 1
        and getattr(flowable._cellvalues[0][0].style, "name", "") == "CalloutBody"
    )


def _list_texts(list_flowable: Any) -> list[str]:
    texts: list[str] = []
    for entry in list_flowable._flowables:
        if isinstance(entry, ListItem):
            for child in entry._flowables:
                if isinstance(child, Paragraph):
                    texts.append(child.getPlainText())
        elif isinstance(entry, Paragraph):
            texts.append(entry.getPlainText())
    return texts


def _table_texts(table: Any) -> list[list[str]]:
    return [[cell.getPlainText() for cell in row] for row in table._cellvalues]


@unittest.skipUnless(REPORTLAB_AVAILABLE, SKIP_REASON)
class MarkdownLayoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.render_pdf = _load_render_pdf()
        cls.pal = cls.render_pdf.palette()
        cls.styles = cls.render_pdf.make_styles(cls.pal)
        cls.available = LETTER[0] - 2 * (0.72 * inch)

    def _to_story(self, md: str) -> list[Any]:
        return self.render_pdf.markdown_to_story(md, self.styles, self.available, self.pal)

    def test_mixed_document_structure_and_order(self) -> None:
        blocks = _content_flowables(self._to_story(MIXED_PROPOSAL_MD))
        expected_types = [
            Paragraph,     # # Synthetic Pilot Proposal
            Paragraph,     # ## 1. Executive Summary
            Paragraph,     # wrapped body paragraph with bold
            Paragraph,     # ### Scope Notes
            ListFlowable,  # 3 consecutive bullets
            Table,         # multiline callout
            Table,         # pipe table (separator omitted)
            PageBreak,     # [PAGE_BREAK]
            Paragraph,     # ## Next Steps
            Paragraph,     # resumed body paragraph
        ]
        self.assertEqual([type(b) for b in blocks], expected_types)

        self.assertEqual(blocks[0].style.name, "Title")
        self.assertEqual(blocks[0].getPlainText(), "Synthetic Pilot Proposal")

        self.assertEqual(blocks[1].style.name, "Heading2")
        self.assertIn("01", blocks[1].getPlainText())
        self.assertIn("Executive Summary", blocks[1].getPlainText())

        self.assertEqual(blocks[2].style.name, "Body")
        self.assertEqual(
            blocks[2].getPlainText(),
            "This synthetic proposal outlines a bounded pilot workflow "
            "with explicit human review before any external action.",
        )
        self.assertIn("<b>explicit human review</b>", blocks[2].text)

        self.assertEqual(blocks[3].style.name, "Heading3")
        self.assertEqual(blocks[3].getPlainText(), "Scope Notes")

        self.assertEqual(
            _list_texts(blocks[4]),
            [
                "Capture incoming requests with source metadata.",
                "Classify requests with confidence thresholds.",
                "Route exceptions to a reviewer queue.",
            ],
        )

        self.assertTrue(_is_callout(blocks[5]))
        callout_para = blocks[5]._cellvalues[0][0]
        self.assertEqual(
            callout_para.getPlainText(),
            "All external replies remain queued for human approval. "
            "No production writes happen automatically during the pilot.",
        )

        self.assertFalse(_is_callout(blocks[6]))
        rows = _table_texts(blocks[6])
        self.assertEqual(
            rows,
            [
                ["Phase", "Deliverable", "Gate"],
                ["Week 1", "Discovery brief", "Sponsor sign-off"],
                ["Week 2", "Pilot runbook", "Approval required"],
            ],
        )
        self.assertIn("<b>Approval required</b>", blocks[6]._cellvalues[2][2].text)

        self.assertIsInstance(blocks[7], PageBreak)

        self.assertEqual(blocks[8].style.name, "Heading2")
        self.assertEqual(blocks[8].getPlainText(), "Next Steps")

        self.assertEqual(blocks[9].style.name, "Body")
        self.assertEqual(
            blocks[9].getPlainText(),
            "Body text resumes after the explicit page break with schedule notes.",
        )

    def test_adjacent_blocks_without_blank_lines_are_not_swallowed(self) -> None:
        blocks = _content_flowables(self._to_story(ADJACENT_BLOCKS_MD))
        expected_types = [
            Paragraph,     # wrapped paragraph
            Paragraph,     # # Adjacent H1
            Paragraph,     # wrapped paragraph
            Paragraph,     # ## Adjacent H2
            Paragraph,     # intro before H3
            Paragraph,     # ### Adjacent H3
            Paragraph,     # intro before list
            ListFlowable,  # consecutive bullets
            Table,         # multiline callout
            Table,         # pipe table
            PageBreak,     # [PAGE_BREAK]
            Paragraph,     # resumed body after break
        ]
        self.assertEqual([type(b) for b in blocks], expected_types)

        self.assertEqual(blocks[0].getPlainText(), "First wrapped line second wrapped line.")
        self.assertEqual(blocks[1].style.name, "Title")
        self.assertEqual(blocks[1].getPlainText(), "Adjacent H1")

        self.assertEqual(blocks[2].getPlainText(), "Lead paragraph line one lead paragraph line two.")
        self.assertEqual(blocks[3].style.name, "Heading2")
        self.assertEqual(blocks[3].getPlainText(), "Adjacent H2")

        self.assertEqual(blocks[4].getPlainText(), "Intro before H3.")
        self.assertEqual(blocks[5].style.name, "Heading3")
        self.assertEqual(blocks[5].getPlainText(), "Adjacent H3")

        self.assertEqual(blocks[6].getPlainText(), "Intro before list.")
        self.assertEqual(_list_texts(blocks[7]), ["First bullet", "Second bullet"])

        self.assertTrue(_is_callout(blocks[8]))
        self.assertEqual(
            blocks[8]._cellvalues[0][0].getPlainText(),
            "First callout line second callout line.",
        )

        self.assertFalse(_is_callout(blocks[9]))
        self.assertEqual(_table_texts(blocks[9]), [["Item", "Owner"], ["Checklist", "Ops"]])

        self.assertIsInstance(blocks[10], PageBreak)
        self.assertEqual(blocks[11].style.name, "Body")
        self.assertEqual(blocks[11].getPlainText(), "Resumed body after adjacent break.")

    def test_paragraph_immediately_before_page_break(self) -> None:
        md = "Closing line before break.\n[PAGE_BREAK]\nOpening line after break."
        blocks = _content_flowables(self._to_story(md))
        self.assertEqual([type(b) for b in blocks], [Paragraph, PageBreak, Paragraph])
        self.assertEqual(blocks[0].getPlainText(), "Closing line before break.")
        self.assertEqual(blocks[2].getPlainText(), "Opening line after break.")

    def test_table_separator_omitted_and_header_cells_preserved(self) -> None:
        lines = [
            "| Item | Status | Notes |",
            "| --- | :---: | ---: |",
            "| Alpha | Ready | **Approved** |",
            "| Beta | Pending |",
        ]
        parsed = self.render_pdf.parse_table_rows(lines)
        self.assertEqual(len(parsed), 3)
        self.assertFalse(any(self.render_pdf.is_table_sep(row) for row in parsed))

        table = self.render_pdf.make_table(lines, self.styles, self.available, self.pal)
        self.assertEqual(table.repeatRows, 1)
        self.assertEqual(
            _table_texts(table),
            [
                ["Item", "Status", "Notes"],
                ["Alpha", "Ready", "Approved"],
                ["Beta", "Pending", ""],
            ],
        )
        for cell in table._cellvalues[0]:
            self.assertEqual(cell.style.name, "TableHeader")
        for row in table._cellvalues[1:]:
            for cell in row:
                self.assertEqual(cell.style.name, "TableCell")
        self.assertIn("<b>Approved</b>", table._cellvalues[1][2].text)

    def test_inline_markup_and_block_start_helpers(self) -> None:
        self.assertEqual(
            self.render_pdf.inline_markup("A & B <tag> **bold** __strong__<br/>next"),
            "A &amp; B &lt;tag&gt; <b>bold</b> <b>strong</b><br/>next",
        )
        self.assertEqual(
            self.render_pdf.paragraph_text(["First line  ", "second line", "third line"]),
            "First line<br/>second line third line",
        )
        for starter in ("# H1", "## H2", "### H3", "- bullet", "| col |", "> quote", "[PAGE_BREAK]"):
            with self.subTest(starter=starter):
                self.assertTrue(self.render_pdf.is_block_start(starter))
        self.assertFalse(self.render_pdf.is_block_start("Ordinary prose line."))

    def test_temporary_pdf_build_from_mixed_document(self) -> None:
        cfg = {
            "logo": None,
            "title": "Synthetic Pilot Proposal",
            "eyebrow": "Synthetic Org",
            "doc_type": "PROPOSAL",
            "subtitle": "Prepared for synthetic review",
            "meta": [("DOCUMENT NO.", "SYN-0001"), ("DATE", "2026-01-15")],
            "doc_id": "SYN-0001",
            "watermark": "",
            "footer": "Synthetic footer",
            "disclaimer": "",
            "cover": False,
        }
        with tempfile.TemporaryDirectory() as tmp:
            out_pdf = Path(tmp) / "mixed.pdf"
            self.render_pdf.build_pdf(MIXED_PROPOSAL_MD, cfg, out_pdf)
            self.assertTrue(out_pdf.exists())
            data = out_pdf.read_bytes()
            self.assertTrue(data.startswith(b"%PDF-"))
            self.assertGreater(len(data), 1000)
            pages = re.findall(rb"/Type\s*/Page\b(?!s)", data)
            self.assertGreaterEqual(len(pages), 2)


if __name__ == "__main__":
    unittest.main()
