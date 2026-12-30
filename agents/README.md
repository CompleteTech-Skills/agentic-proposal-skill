# Agent Interface Metadata (`agents/openai.yaml`)

This directory holds host-specific agent interface metadata for **`agentic-proposal-skill`**.

## Intentional Codex Exception

[`agents/openai.yaml`](openai.yaml) sets:

```yaml
policy:
  allow_implicit_invocation: false
```

This is an intentional Codex-specific policy setting. It disables **implicit invocation** in Codex so the skill is not triggered automatically during unrelated turns or before the user explicitly asks to prepare a commercial scope document, proposal, or SOW draft. Because proposals and statements of work carry commercial, scope, and approval boundaries, this metadata keeps activation explicit rather than automatic.

`policy.allow_implicit_invocation: false` is kept intentionally; do not remove it to silence cross-harness policy notices without an explicit owner decision.

## Other Hosts

`agents/openai.yaml` is Codex/OpenAI interface metadata. Other agent hosts (such as Claude Code, Copilot CLI, Hermes, OpenClaw, OpenCode, or Pi) may ignore this file or its `policy` block and apply their own discovery, activation, and permission mechanisms.

For the common skill selection rules, workflow boundaries, quality rules, and template guide that apply across all hosts, read [`SKILL.md`](../SKILL.md).

## Explicit Request Example (Synthetic Facts)

Use the existing skill key `agentic-proposal-skill` when invoking the skill explicitly in Codex (via `$agentic-proposal-skill`) or in another host's activation mechanism.

Example using synthetic facts:

```text
Use $agentic-proposal-skill to draft a one-page-pilot-proposal for Example Corp covering an inbound support email triage pilot.
Verified facts:
- Workflow: classify, draft, and route inbound support emails for human review (no autonomous sending).
- Duration and fee: 8-week pilot, USD 28,000 fixed fee (illustrative synthetic figures).
- Approval owner: TBD (Operations Lead to confirm).
- Acceptance criteria: routing accuracy >= 90% on a held-out labeled test set; zero unapproved sends.
Keep missing commercial terms, legal terms, and dates marked as TBD.
Do not send the proposal or treat the draft as approved.
```

## Requesting a Draft When Facts Are Missing

If verified discovery facts are incomplete, explicitly ask for a draft with placeholders instead of inventing details:

```text
Use $agentic-proposal-skill to prepare a discovery-recap or one-page-pilot-proposal draft for Example Corp.
Mark every missing client detail, timeline, pricing figure, legal term, metric, or approval owner as TBD, and list the open questions needed before commercial review.
```

See [`SKILL.md`](../SKILL.md) for choosing the right document type when the buyer has not yet agreed on a workflow and success criteria (for example, `discovery-recap`, `workflow-assessment-proposal`, or `post-discovery-recommended-pilot-memo` before a full `statement-of-work`).

## Human Review and Consent Boundaries

All generated drafts and rendered PDFs are **not** approved commercial commitments. Human review is required before any external handoff, signature, billing, or follow-on action:

- **Fact verification:** Confirm all client names, scope boundaries, timelines, pricing, metrics, assumptions, exclusions, risks, and dependencies against verified discovery.
- **Placeholder cleanup:** Resolve every `TBD` and remove any demo watermark only after the content is finalized for authorized review.
- **Approval owner sign-off:** Confirm the named approval owner has reviewed and approved the exact artifact before sending it to a buyer or passing it to `agentic-contract-skill`, `agentic-invoice-skill`, or `agentic-email-skill`.
- **Visual and content inspection:** Open the rendered PDF and verify layout, branding (`assets/logo.png` per [`BRAND_ASSETS.md`](../BRAND_ASSETS.md)), tables, and page breaks.
- **No implicit actions:** This skill is local-only and does not send proposals, publish artifacts, move money, sign agreements, grant approval, or contact external services. Preserving `allow_implicit_invocation: false` reinforces this explicit-consent boundary in Codex.
