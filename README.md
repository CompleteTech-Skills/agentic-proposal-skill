**CompleteTech LLC Skills** · [Start here](ONBOARDING.md) · [Agent instructions](SKILL.md) · [Skill library](https://github.com/CompleteTech-Skills/agentic-services-orchestrator-skill/blob/main/references/skill-family.md) · [Contributing](CONTRIBUTING.md)

# Agentic Proposal Skill

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/CompleteTech-Skills/agentic-proposal-skill/5c1c15bd470b8dbe0a475f6599d5378b2e07a1b3/assets/logo-dark.png">
    <img src="https://raw.githubusercontent.com/CompleteTech-Skills/agentic-proposal-skill/5c1c15bd470b8dbe0a475f6599d5378b2e07a1b3/assets/logo.png" alt="CompleteTech LLC logo" width="260">
  </picture>
</p>

A CompleteTech LLC Codex skill for creating proposal and SOW-style documents for agentic development opportunities.

## About

Part of the CompleteTech LLC agentic services skill library. This skill turns verified discovery into buyer-facing proposals, SOWs, pilot recommendations, roadmaps, risk plans, and approval artifacts.

## Explicit activation

Ask for this skill by name. Codex uses `agents/openai.yaml` to prevent automatic activation. Claude Code, Copilot CLI and OpenClaw use `disable-model-invocation` in `SKILL.md`.

- In pi, load the skill with `/skill:agentic-proposal-skill`. Its absence from the model’s list is intentional.
- Hermes and OpenCode ignore the activation flag. Keep this skill out of automatic discovery on those hosts unless the operator can enforce explicit selection.

A draft still requires human approval before any external use.

## OpenClaw / ClawHub Metadata

- Skill key: `agentic-proposal-skill`
- Version-ready metadata: `1.0.2`
- Homepage: https://github.com/CompleteTech-Skills/agentic-proposal-skill
- README: https://github.com/CompleteTech-Skills/agentic-proposal-skill#readme
- Runtime binaries: `python3`
- Python packages: `reportlab==4.5.1` (optional PNG preview: `pypdfium2==5.16.0`, `pillow==13.0.0`)
- Intended registry/discovery tags: `latest`, `completetech`, `codex-skill`, `agentic-development`, `agentic-workflows`, `proposal`, `sow`, `sales`, `pdf`, `pdf-generator`
- License: repository code, templates, and documentation use MIT; ClawHub publishing is intentionally skipped for now.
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

- Selects the right proposal document by buyer stage and decision need.
- Drafts discovery recaps, one-page pilots, full proposals, SOWs, roadmaps, evaluation plans, risk/control plans, change orders, retainer proposals, and buyer approval summaries.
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

## Quick Start

```bash
python3 scripts/render_proposal.py --list
python3 scripts/render_proposal.py \
  --template one-page-pilot-proposal \
  --var client_name=Acme \
  --var workflow="support triage" \
  --var pain="manual queue review is slowing response times"
```

Rendered templates are drafts. Replace placeholders with verified client, scope, timeline, pricing, risk, and approval details before use.

## Example

![Support Email Triage Agent — Pilot Proposal preview](https://raw.githubusercontent.com/CompleteTech-Skills/agentic-proposal-skill/5c1c15bd470b8dbe0a475f6599d5378b2e07a1b3/assets/examples/example.png)

Read the [Markdown source](assets/examples/example.md). Download the [PDF](https://raw.githubusercontent.com/CompleteTech-Skills/agentic-proposal-skill/5c1c15bd470b8dbe0a475f6599d5378b2e07a1b3/assets/examples/example.pdf) or [DOCX](https://raw.githubusercontent.com/CompleteTech-Skills/agentic-proposal-skill/5c1c15bd470b8dbe0a475f6599d5378b2e07a1b3/assets/examples/example.docx).

**Pilot proposal: Northwind Trading Co. — Customer Support Email Triage Agent**

- Scope: bounded, evaluation-first 8-week pilot to classify, draft, and route inbound support email.
- Commercials: USD 28,000 fixed fee, USD 8,400 deposit, Net 15.
- Acceptance: routing accuracy ≥ 90% on a held-out labeled test set; zero unapproved sends.
- Out of scope: autonomous sending and production deployment (handled by change order).

The full checkout includes the example files in `assets/examples/`. The text-only bundle includes the Markdown source. The preview and downloads above point to the matching files on GitHub.

To reproduce the example from its source in a full checkout, write a new PDF and preview to `output/` without changing the originals.

```bash
python3 -m pip install -r requirements.txt
python3 scripts/render_pdf.py \
  --markdown assets/examples/example.md --out output/example.pdf --png output/example.png \
  --bundled-logo --title "Support Email Triage Agent — Pilot Proposal" \
  --doc-type "PROPOSAL / STATEMENT OF WORK" --subtitle "Prepared for <b>Northwind Trading Co.</b>" \
  --meta "PROPOSAL NO.=PRO-2026-0188" --meta "DATE=2026-05-20" --meta "VALID THROUGH=2026-06-20" \
  --footer "CompleteTech LLC — pilot proposal — demonstration artifact"
```

For a text-only installation, omit `--bundled-logo` or supply approved artwork with `--logo PATH`. Use the Quick Start template and `--var key=value` for your own proposal.

## Brand Notes

Use a direct, concrete, low-hype tone. Present agentic development as bounded workflow implementation: workflow discovery, tool routing, retrieval, approval gates, evaluation examples, logs, monitoring, documentation, and handoff. Do not invent proof, regulated-use assurances, legal claims, savings metrics, or client facts.

## License

Code, templates, and documentation are licensed under the MIT License. CompleteTech LLC names, logos, seals, and brand assets are reserved and are not licensed for reuse except to identify this project. See `LICENSE` and `BRAND_ASSETS.md`.

## Network Boundary

This skill is local-only. It does not include outbound network helpers, callbacks, or any helper that posts proposal run metadata to an external service.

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
