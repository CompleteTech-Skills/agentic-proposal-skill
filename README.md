<!-- showcase:banner:start -->
<p align="center">
  <img src="docs/images/banner.png" alt="agentic-proposal-skill by CompleteTech LLC" width="100%">
</p>
<!-- showcase:banner:end -->

<!-- showcase:nav:start -->
**CompleteTech LLC Skills** · [Start here](ONBOARDING.md) · [Agent instructions](SKILL.md) · [Skill library](https://github.com/CompleteTech-Skills/agentic-services-orchestrator-skill/blob/main/references/skill-family.md) · [Contributing](CONTRIBUTING.md)
<!-- showcase:nav:end -->

<div align="center">

# Agentic Proposal Skill

<!-- showcase:badges:start -->
![Language Python](https://img.shields.io/badge/language-Python-1E3A8A)
![Agent skill](https://img.shields.io/badge/agent%20skill-Claude%20%7C%20Codex-005ADD)
![License MIT](https://img.shields.io/badge/license-MIT-64748B)
<!-- showcase:badges:end -->

<!-- showcase:tagline:start -->
<!-- showcase:tagline:generated sha256=47f33d8342a517acb448f94c008f181dd732003f9f7dcc8c9df61a5ec3a1ff54 -->
**Create branded CompleteTech LLC agentic development proposals, statements of work, and pilot plans as PDFs.**
<!-- showcase:tagline:end -->

</div>

---

A CompleteTech LLC Codex skill for creating proposal and SOW-style documents for agentic development opportunities.

## About

Part of the CompleteTech LLC agentic services skill library. This skill turns verified discovery into buyer-facing proposals, SOWs, pilot recommendations, roadmaps, risk plans, and approval artifacts.

## OpenClaw / ClawHub Metadata

- Skill key: `agentic-proposal-skill`
- Version: `1.0.2` (from `SKILL.md`)
- Homepage: https://github.com/CompleteTech-Skills/agentic-proposal-skill
- README: https://github.com/CompleteTech-Skills/agentic-proposal-skill#readme
- Runtime binaries: `python3`
- Python packages (`requirements.txt`): `reportlab>=4.0` for PDF rendering; optional PNG preview: `pypdfium2>=4.30`, `pillow>=13.0.0`. `SKILL.md` also declares `pyyaml>=6.0` for the quality validator.
- Registry/discovery tags: `latest`, `agentic-ai`, `pdf-generator`, `proposal`, `sow`, `completetech`, `codex-skill`, `agentic-development`, `agentic-workflows`, `sales`, `pdf`
- License: repository code, templates, and documentation use MIT; the repository is prepared for ClawHub publishing, not yet published (see `CLAW_HUB_PUBLISHING.md`).
- Brand assets: CompleteTech LLC names, logos, seals, and brand assets are reserved; see `BRAND_ASSETS.md`.

## Workflow Diagram

Source: [assets/diagrams/workflow.mmd](assets/diagrams/workflow.mmd).


```mermaid
flowchart LR
  A[Discovery facts] --> B[Buyer decision need]
  B --> C[Proposal type]
  C --> D[Scope, assumptions, risks, and acceptance criteria]
  D --> E{Approval-ready?}
  E -->|No| F[Clarify gaps]
  E -->|Yes| G[Proposal, SOW, or approval summary]
  classDef source fill:#eef6ff,stroke:#3778c2,color:#102a43;
  classDef gate fill:#fff7e6,stroke:#c97a12,color:#3d2600;
  classDef output fill:#eefaf0,stroke:#2f8f46,color:#12351d;
  class A,B,C,D source;
  class E gate;
  class F,G output;
```

## What It Does

- Guides the choice of proposal document by buyer stage and decision need (see `SKILL.md`).
- Provides 26 templates for discovery recaps, one-page pilots, full proposals, SOWs, roadmaps, evaluation plans, risk/control plans, change orders, retainer proposals, and buyer approval summaries.
- Bridges the gap between outreach emails and signed contracts/invoices.
- Keeps the offer focused on practical, bounded agentic workflow implementation with human approval gates, evaluation, monitoring, documentation, support, and handoff.

## Contents

- `SKILL.md` - operating instructions and proposal-selection guide.
- `references/proposal-catalog.md` - reusable proposal and SOW templates.
- `references/use-case-decision-table.md` - quick guide for choosing the right document.
- `references/proposal-lifecycle.md` - end-to-end proposal flow and handoff points.
- `references/proposal-positioning.md` - CompleteTech LLC proposal language and guardrails.
- `scripts/render_proposal.py` - deterministic template listing and rendering helper.
- `scripts/render_pdf.py` - branded CompleteTech PDF generator (Markdown -> PDF + optional PNG preview).
- `requirements.txt` - Python dependencies for branded PDF rendering.
- `references/template-index.json` - template IDs, stages and types that the renderer reads.
- `scripts/validate_quality.py` - quality gate: lint, parsing, Mermaid rendering, smoke tests and ClawHub bundle readiness.
- `scripts/validate_package.py` - read-only check of the skill package files, links and images.
- `tests/test_package_contract.py` - synthetic regression tests for the package contract.
- `assets/` - logo, icon, social preview, the workflow diagram source, and the rendered example in `assets/examples/`.
- `agents/openai.yaml` - agent interface metadata.
- `skill-package.json` - package metadata: entry points, example input and network mode.
- `pyproject.toml` - Ruff lint settings.
- `.github/workflows/` - CI: the package contract tests and the quality gate.
- `ONBOARDING.md` - first-use guide for the skill.
- `QUALITY.md` - how to run the production-readiness checks.
- `CONTRIBUTING.md`, `AGENTS.md`, `BRANDING.md` - contributor, maintainer and branding rules.
- `CLAW_HUB_PUBLISHING.md` - what the ClawHub text bundle includes and how it is published.
- `BRAND_ASSETS.md` - the reserved CompleteTech LLC brand assets.
- `docs/images/` - banner and card images.
- `examples/` - folder for runnable example inputs; the rendered demo is in `assets/examples/`.

## Quick Start

```bash
pip install -r requirements.txt
python3 scripts/render_proposal.py --list
python3 scripts/render_proposal.py \
  --template one-page-pilot-proposal \
  --var client_name=Acme \
  --var workflow="support triage" \
  --var pain="manual queue review is slowing response times"
```

The renderer prints the filled Markdown. Unless `--no-pdf` is given, it also writes a PDF to the `--out` path, or to `output/<template>.pdf` by default. `--stage` and `--type` filter the `--list` output.

Rendered templates are drafts. Replace placeholders with verified client, scope, timeline, pricing, risk, and approval details before use.

## Example

Preview: [Support Email Triage Agent — Pilot Proposal preview (PNG)](assets/examples/example.png) · [PDF](assets/examples/example.pdf).

Example files: [Markdown](assets/examples/example.md) · [PDF](assets/examples/example.pdf) · [DOCX](assets/examples/example.docx).

**Pilot proposal: Northwind Trading Co. — Customer Support Email Triage Agent**

- Scope: bounded, evaluation-first 8-week pilot to classify, draft, and route inbound support email.
- Commercials: USD 28,000 fixed fee, USD 8,400 deposit, Net 15.
- Acceptance: routing accuracy ≥ 90% on a held-out labeled test set; zero unapproved sends.
- Out of scope: autonomous sending and production deployment (handled by change order).

Generate it in one command (branded PDF + Markdown, like the contract skill):

```bash
pip install -r requirements.txt
python3 scripts/render_proposal.py --template one-page-pilot-proposal \
  --out assets/examples/example.pdf --png assets/examples/example.png \
  --markdown-out assets/examples/example.md \
  --logo assets/logo.png --title "Support Email Triage Agent — Pilot Proposal" --doc-type "PROPOSAL / STATEMENT OF WORK" \
  --subtitle "Prepared for <b>Northwind Trading Co.</b>" --meta "PROPOSAL NO.=PRO-2026-0188" --meta "DATE=2026-05-20"
```

The committed `example.{md,pdf,png}` use curated, realistic demonstration data for the Northwind Trading Co. support-triage pilot; pass `--var key=value` to fill template placeholders with your own facts.

## Brand Notes

Use a direct, concrete, low-hype tone. Present agentic development as bounded workflow implementation: workflow discovery, tool routing, retrieval, approval gates, evaluation examples, logs, monitoring, documentation, and handoff. Do not invent proof, regulated-use assurances, legal claims, savings metrics, or client facts.

## Runtime Permissions

The renderer (`scripts/render_proposal.py`) reads `references/template-index.json` and `references/proposal-catalog.md`. It prints the filled Markdown to standard output. It writes a Markdown file only with `--markdown-out`, and a PNG preview only with `--png`. It writes a PDF to `--out`, or to `output/<template>.pdf` by default; `--no-pdf` skips the PDF. If reportlab is not installed, the PDF step is skipped with a message. The PDF uses `assets/logo.png` unless `--logo` is given, and carries a `DEMO DRAFT` watermark unless `--watermark ""` is passed. It does not send proposals or contact external services.

## Network Boundary

This skill is local-only. It does not include outbound network helpers, callbacks, or any helper that posts proposal run metadata to an external service.

## License

Code, templates, and documentation are licensed under the MIT License. CompleteTech LLC names, logos, seals, and brand assets are reserved and are not licensed for reuse except to identify this project. See `LICENSE` and `BRAND_ASSETS.md`.

<!-- showcase:credit:start -->
<!-- generated-by: github-showcase-skill v=1.0.0 std=ct-std-v1 -->
<p align="center"><sub>README styled with <a href="https://github.com/CompleteTech-Skills/github-showcase-skill">github-showcase-skill</a> by CompleteTech LLC · <a href="https://github.com/CompleteTech-Skills/github-showcase-skill#quick-start">Get the skill</a></sub></p>
<!-- showcase:credit:end -->

<!-- showcase:footer:start -->
<p align="center">
  <a href="https://www.complete.tech">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/CompleteTech-Skills/github-showcase-skill/main/assets/brand/logo-dark.png">
      <img src="https://raw.githubusercontent.com/CompleteTech-Skills/github-showcase-skill/main/assets/brand/logo.png" alt="CompleteTech LLC" width="200">
    </picture>
  </a>
  <br>
  Built by <a href="https://www.complete.tech">CompleteTech LLC</a> · Innovation at Every Integration
</p>
<!-- showcase:footer:end -->
