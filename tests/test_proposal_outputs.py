"""Synthetic CLI boundary tests for proposal rendering outputs."""

from __future__ import annotations

import contextlib
import importlib.util
import io
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "render_proposal.py"
SPEC = importlib.util.spec_from_file_location("render_proposal", SCRIPT)
assert SPEC and SPEC.loader
render_proposal = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(render_proposal)


class ProposalOutputTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.template = render_proposal.load_index()[0]["id"]

    def run_cli(self, *args: str, import_hook=None):
        stdout, stderr = io.StringIO(), io.StringIO()
        with patch.object(sys, "argv", [str(SCRIPT), *args]), \
                contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            if import_hook:
                with patch("builtins.__import__", side_effect=import_hook):
                    code = render_proposal.main()
            else:
                code = render_proposal.main()
        return code, stdout.getvalue(), stderr.getvalue()

    def test_markdown_only_with_destination_creates_parent_and_preserves_stdout(self):
        destination = self.root / "nested" / "draft.md"
        code, stdout, stderr = self.run_cli(
            "--template", self.template, "--var", "client_name=R&D", "--no-pdf",
            "--markdown-out", str(destination),
        )
        self.assertEqual(code, 0)
        self.assertEqual(stderr, "")
        self.assertEqual(destination.read_text(encoding="utf-8"), stdout.rstrip("\n"))
        self.assertIn("R&D", stdout)

    def test_markdown_only_without_destination_only_prints(self):
        code, stdout, stderr = self.run_cli("--template", self.template, "--no-pdf")
        self.assertEqual(code, 0)
        self.assertTrue(stdout)
        self.assertEqual(stderr, "")
        self.assertFalse(list(self.root.iterdir()))

    def test_missing_pdf_dependency_still_writes_markdown_once(self):
        destination = self.root / "draft" / "proposal.md"
        calls = 0

        def missing_reportlab(name, globals=None, locals=None, fromlist=(), level=0):
            nonlocal calls
            if name == "render_pdf":
                calls += 1
                raise ImportError("synthetic missing ReportLab")
            return original_import(name, globals, locals, fromlist, level)

        original_import = __import__
        code, stdout, stderr = self.run_cli(
            "--template", self.template, "--markdown-out", str(destination),
            import_hook=missing_reportlab,
        )
        self.assertEqual(code, 0)
        self.assertEqual(destination.read_text(encoding="utf-8"), stdout.rstrip("\n"))
        self.assertEqual(calls, 1)
        self.assertIn("[skip PDF] synthetic missing ReportLab", stderr)

    def test_pdf_options_and_preview_order_at_cli_boundary(self):
        events = []
        pdf_module = types.ModuleType("render_pdf")

        def build_pdf(markdown, cfg, out_path):
            events.append(("pdf", markdown, cfg, Path(out_path)))

        def montage(pdf_path, png_path):
            events.append(("preview", Path(pdf_path), Path(png_path)))

        pdf_module.build_pdf = build_pdf
        pdf_module.montage = montage
        with patch.dict(sys.modules, {"render_pdf": pdf_module}):
            code, stdout, stderr = self.run_cli("--template", self.template)
        self.assertEqual(code, 0)
        self.assertTrue(stdout)
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0][0], "pdf")
        self.assertEqual(events[0][3], render_proposal.ROOT / "output" / f"{self.template}.pdf")
        self.assertEqual(events[0][2]["logo"], render_proposal.ROOT / "assets" / "logo.png")
        self.assertEqual(events[0][2]["watermark"], "DEMO DRAFT")
        self.assertIn("PDF: ", stderr)

        events.clear()
        logo = self.root / "synthetic-logo.png"
        logo.write_bytes(b"synthetic logo")
        pdf_path = self.root / "pdf" / "explicit.pdf"
        png_path = self.root / "preview" / "explicit.png"
        md_path = self.root / "md" / "draft.md"
        with patch.dict(sys.modules, {"render_pdf": pdf_module}):
            code, stdout, stderr = self.run_cli(
                "--template", self.template, "--out", str(pdf_path),
                "--markdown-out", str(md_path), "--logo", str(logo),
                "--watermark", "", "--no-cover", "--meta", "REF=alpha",
                "--meta", "REF=beta", "--png", str(png_path),
            )
        self.assertEqual(code, 0)
        self.assertEqual(md_path.read_text(encoding="utf-8"), stdout.rstrip("\n"))
        self.assertEqual([event[0] for event in events], ["pdf", "preview"])
        _, markdown, cfg, got_pdf = events[0]
        self.assertEqual(markdown, stdout.rstrip("\n"))
        self.assertEqual(got_pdf, pdf_path)
        self.assertEqual(cfg["logo"], logo)
        self.assertEqual(cfg["watermark"], "")
        self.assertFalse(cfg["cover"])
        self.assertEqual(cfg["meta"], [("REF", "alpha"), ("REF", "beta")])
        self.assertEqual(cfg["doc_id"], "alpha")
        self.assertEqual(events[1], ("preview", pdf_path, png_path))
        self.assertIn("PDF: ", stderr)

    def test_preview_is_not_called_without_explicit_request(self):
        events = []
        pdf_module = types.ModuleType("render_pdf")
        pdf_module.build_pdf = lambda markdown, cfg, output: events.append("pdf")
        pdf_module.montage = lambda output, preview: events.append("preview")
        with patch.dict(sys.modules, {"render_pdf": pdf_module}):
            code, _, _ = self.run_cli("--template", self.template, "--out", str(self.root / "out.pdf"))
        self.assertEqual(code, 0)
        self.assertEqual(events, ["pdf"])


if __name__ == "__main__":
    unittest.main()
