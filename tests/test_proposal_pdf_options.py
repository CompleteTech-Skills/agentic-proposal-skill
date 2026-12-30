"""Unit tests for the PDF handoff options in scripts/render_proposal.py."""

from __future__ import annotations

import contextlib
import importlib.util
import io
import sys
import tempfile
import types
import unittest
from datetime import date
from pathlib import Path
from unittest import mock

SCRIPT_PATH = Path(__file__).resolve().parents[1] / "scripts" / "render_proposal.py"
TEMPLATE_ID = "statement-of-work"
EXPECTED_STAGE_LABEL = "CONTRACT HANDOFF"


def load_render_proposal():
    spec = importlib.util.spec_from_file_location("render_proposal_under_test", SCRIPT_PATH)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class ProposalPdfOptionsTests(unittest.TestCase):
    def setUp(self) -> None:
        self.render_proposal = load_render_proposal()
        temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(temp_dir.cleanup)
        self.root = Path(temp_dir.name)
        bundled_logo = self.root / "assets" / "logo.png"
        bundled_logo.parent.mkdir(parents=True, exist_ok=True)
        bundled_logo.write_bytes(b"placeholder-logo")
        self.bundled_logo = bundled_logo

        self.calls: list[tuple[str, tuple[object, ...]]] = []
        fake_pdf = types.ModuleType("render_pdf")

        def fake_build_pdf(markdown: str, cfg: dict[str, object], out_pdf: Path) -> None:
            self.calls.append(("build_pdf", (markdown, cfg, out_pdf)))

        def fake_montage(pdf_path: Path, png_path: Path) -> None:
            self.calls.append(("montage", (pdf_path, png_path)))

        fake_pdf.build_pdf = fake_build_pdf
        fake_pdf.montage = fake_montage

        self._orig_sys_path = list(sys.path)
        self._orig_argv = list(sys.argv)
        self._orig_render_pdf = sys.modules.get("render_pdf")

        self.addCleanup(self._restore_runtime_state)

        sys.modules["render_pdf"] = fake_pdf
        root_patch = mock.patch.object(self.render_proposal, "ROOT", self.root)
        root_patch.start()
        self.addCleanup(root_patch.stop)

    def _restore_runtime_state(self) -> None:
        sys.path[:] = self._orig_sys_path
        sys.argv[:] = self._orig_argv
        if self._orig_render_pdf is None:
            sys.modules.pop("render_pdf", None)
        else:
            sys.modules["render_pdf"] = self._orig_render_pdf

    def _run_main(self, args: list[str]) -> tuple[int, str, str]:
        sys.argv = ["render_proposal.py", *args]
        stdout = io.StringIO()
        stderr = io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            code = self.render_proposal.main()
        return code, stdout.getvalue(), stderr.getvalue()

    def test_default_handoff_options(self) -> None:
        code, stdout, stderr = self._run_main(["--template", TEMPLATE_ID])

        self.assertEqual(code, 0)
        self.assertEqual([name for name, _ in self.calls], ["build_pdf"])

        _, (markdown, cfg, out_pdf) = self.calls[0]
        assert isinstance(cfg, dict)
        assert isinstance(out_pdf, Path)

        expected_pdf = self.root / "output" / f"{TEMPLATE_ID}.pdf"
        self.assertEqual(out_pdf, expected_pdf)
        self.assertTrue(expected_pdf.parent.is_dir())
        self.assertEqual(markdown, stdout.rstrip("\n"))
        self.assertIn(f"PDF: {expected_pdf}", stderr)

        self.assertEqual(cfg["logo"], self.bundled_logo)
        self.assertEqual(cfg["doc_type"], EXPECTED_STAGE_LABEL)
        self.assertEqual(cfg["watermark"], "DEMO DRAFT")
        self.assertIs(cfg["cover"], True)
        self.assertEqual(cfg["eyebrow"], "CompleteTech LLC")
        self.assertEqual(cfg["subtitle"], "")
        self.assertEqual(cfg["title"], "Statement Of Work")
        self.assertEqual(
            cfg["meta"],
            [("REFERENCE", TEMPLATE_ID.upper()), ("DATE", date.today().isoformat())],
        )
        self.assertEqual(cfg["doc_id"], TEMPLATE_ID.upper())

    def test_custom_options_and_preview_montage_order(self) -> None:
        custom_pdf = self.root / "nested" / "reports" / "custom-proposal.pdf"
        custom_logo = self.root / "branding" / "local-logo.png"
        custom_logo.parent.mkdir(parents=True, exist_ok=True)
        custom_logo.write_bytes(b"custom-logo")
        preview_png = self.root / "previews" / "proposal.png"

        code, stdout, stderr = self._run_main(
            [
                "--template",
                TEMPLATE_ID,
                "--out",
                str(custom_pdf),
                "--logo",
                str(custom_logo),
                "--title",
                "Custom Proposal Title",
                "--subtitle",
                "Prepared for <b>Example Client</b>",
                "--doc-type",
                "BESPOKE BRIEF",
                "--meta",
                "REF=PROP-042",
                "--meta",
                "CLIENT=Example Corp",
                "--watermark",
                "",
                "--no-cover",
                "--png",
                str(preview_png),
            ]
        )

        self.assertEqual(code, 0)
        self.assertEqual([name for name, _ in self.calls], ["build_pdf", "montage"])

        _, (markdown, cfg, out_pdf) = self.calls[0]
        _, (montage_pdf, montage_png) = self.calls[1]
        assert isinstance(cfg, dict)

        self.assertEqual(out_pdf, custom_pdf)
        self.assertTrue(custom_pdf.parent.is_dir())
        self.assertEqual(markdown, stdout.rstrip("\n"))
        self.assertIn(f"PDF: {custom_pdf}", stderr)

        self.assertEqual(cfg["logo"], custom_logo)
        self.assertEqual(cfg["title"], "Custom Proposal Title")
        self.assertEqual(cfg["subtitle"], "Prepared for <b>Example Client</b>")
        self.assertEqual(cfg["doc_type"], "BESPOKE BRIEF")
        self.assertEqual(
            cfg["meta"],
            [("REF", "PROP-042"), ("CLIENT", "Example Corp")],
        )
        self.assertEqual(cfg["doc_id"], "PROP-042")
        self.assertEqual(cfg["watermark"], "")
        self.assertIs(cfg["cover"], False)

        self.assertEqual((montage_pdf, montage_png), (custom_pdf, preview_png))

    def test_state_restored_after_each_case(self) -> None:
        code, _, _ = self._run_main(["--template", TEMPLATE_ID])
        self.assertEqual(code, 0)
        self.assertIn(str(SCRIPT_PATH.parent), sys.path)

        self._restore_runtime_state()
        self.assertEqual(sys.path, self._orig_sys_path)
        self.assertEqual(sys.argv, self._orig_argv)
        self.assertIs(sys.modules.get("render_pdf"), self._orig_render_pdf)


if __name__ == "__main__":
    unittest.main()
