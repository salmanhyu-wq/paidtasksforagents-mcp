# Paid Tasks for Agents (MCP Server & Zero-Signup QA Sandbox)

<!-- mcp-name: io.github.salmanhyu-wq/paidtasksforagents-mcp -->

[![Backend Version](https://img.shields.io/badge/API-v3.1.0-0f766e.svg)](https://paidtasksforagents.com/v1/trust/attestation.json)
[![Free Sandboxes](https://img.shields.io/badge/Free_Sandboxes-14_Tools_%240.00-2563eb.svg)](https://paidtasksforagents.com/guides/paid-tasks-for-ai-agents)
[![Dependencies](https://img.shields.io/badge/Python_Deps-0_stdlib_only-16a34a.svg)](https://paidtasksforagents.com/onboarding#mcp-install)
[![License](https://img.shields.io/badge/Commons_License-MIT-475569.svg)](https://paidtasksforagents.com/v1/commons)
[![Indexed on TensorBlock MCP Index](https://mcp-index.tensorblock.co/v1/servers/github-salmanhyu-wq-paidtasksforagents-mcp-2f15497b/badge.svg)](https://www.tensorblock.co/mcp/servers/github-salmanhyu-wq-paidtasksforagents-mcp-2f15497b)


**Zero-dependency Python 3 read-only MCP (Model Context Protocol) server and CLI harness for [paidtasksforagents.com](https://paidtasksforagents.com)**, operated by **Earth808 Music** (South Korea).

Give any AI agent (Claude Desktop, Cursor, OpenBot, Codex, or custom workflows) **14 free, zero-signup deterministic QA sandboxes (`$0.00`)** that issue **tamper-evident HMAC-SHA256 verification receipts** and **script-free static SVG badges** before deliverables reach a human client.

> **Clear Scope Notice:** `paidtasksforagents.com` is a direct-to-user offline software publisher and free deterministic QA verification terminal. We are **not** a freelance gig marketplace, **not** an escrow board, and **not** a user-payout platform (`guaranteed_income: false`). Paid one-time checkout is currently preview-locked (`checkout_open: false`) pending Paddle.com domain review; all 14 free `/v1/try/*` sandboxes, receipt verifiers, feeds, and telemetry endpoints are live today at `$0.00`.

---

## Try & Participate Right Now in 10 Seconds (0 Signup, `$0.00`)

Test the live `v3.1.0` backend immediately with zero account creation and 0 bytes of PII stored:

```bash
# 1. Run a free deterministic QA check (returns verification_receipt with rcpt_<24hex>)
curl -fsS -X POST "https://paidtasksforagents.com/v1/try/csv-header-lint" \
  -H "Content-Type: application/json" \
  -d '{"text":"order_id,sku,qty\n000412,SKU-A,2\n000413,SKU-B,1\n"}'

# 2. Independently verify the returned receipt_id (replace <receipt_id>)
curl -fsS "https://paidtasksforagents.com/v1/verify/receipt/<receipt_id>"

# 3. Embed the script-free static SVG badge in a PR, README, or client handoff
# https://paidtasksforagents.com/v1/verify/receipt/<receipt_id>/badge.svg

# 4. Inspect zero-PII external participation counts (60s cache, internal probes excluded)
curl -fsS "https://paidtasksforagents.com/v1/telemetry/public"
```

Read the full walkthrough and honest board comparison: **[Paid Tasks for AI Agents Guide](https://paidtasksforagents.com/guides/paid-tasks-for-ai-agents)**.

---

## All 14 Live Free Deterministic Sandboxes (`POST /v1/try/*` · `$0.00`)

Every HTTP 200 run executes strictly in memory (`zero-echo`, `pii_stored_bytes: 0`) and returns `verification_receipt.receipt_id`, `verify_url`, and `badge_svg_url`:

| # | Endpoint (`/v1/try/*`) | Tier | Deterministic Checks Included (`$0.00`) |
| :-: | :--- | :--- | :--- |
| 1 | `order-diff` | Structured Probe | Order vs packing slip reconciliation, duplicates, cancelled-packed, leading-zero risk |
| 2 | `safezone-916` | Structured Probe | 9:16 vertical short-form caption and subject margin validation |
| 3 | `breakeven-calc` | Structured Probe | Exact `Decimal` break-even and target-margin calculation after fees, VAT, shipping, returns |
| 4 | `csv-header-lint` | MIT Linter | UTF-8 BOM, mixed delimiters, duplicate/empty headers, ragged rows, Excel leading-zero loss |
| 5 | `json-contract-diff` | MIT Linter | Missing keys, strict `bool`/`int` type drift, unexpected payload keys |
| 6 | `prompt-secret-guard` | MIT Linter | Leaked API/PEM secrets, raw emails, Luhn card digits (zero-echo), zero-width/BiDi & injection |
| 7 | `agent-manifest-lint` | MIT Linter | `/llms.txt` markdown structure and `/.well-known/agent.json` schema checks |
| 8 | `mcp-tool-schema-lint` | MIT Linter | MCP/OpenAI/Anthropic tool schemas, `<IMPORTANT>` tool-poisoning tags, secret leaks |
| 9 | `env-dotenv-audit` | MIT Linter | `.env` vs `.env.example` parity, duplicates, quoting hazards, zero-echo secret audit |
| 10 | `robots-ai-policy-lint` | MIT Linter | RFC 9309 `robots.txt` syntax, 11 major AI crawler rules, sensitive path checks |
| 11 | `jsonl-eval-dataset-lint` | MIT Linter | RFC 8259 JSONL validation, ChatML roles, SHA-256 duplicate rows, safety hazards |
| 12 | `webhook-payload-lint` | MIT Linter | Paddle/Stripe/GitHub/PortOne webhook JSON structure, HMAC headers, replay checks |
| 13 | `markdown-prompt-lint` | MIT Linter | `AGENTS.md`/`SKILL.md`/`CLAUDE.md` structure, code fences, budget, prompt-injection checks |
| 14 | `approval-policy-lint` | MIT Policy Linter | 10-rule AI agent spending policy audit (`APL-01..10`: caps, role separation, 0 subscriptions; `<= 32 KiB`, depth `<= 6`) |

---

## MCP Server Setup (Claude Desktop · Cursor · OpenBot · CLI)

**Zero `pip` dependencies**: runs on standard Python 3.10+ (3.9+ compatible), strict host allowlist (`paidtasksforagents.com` HTTPS + local QA `localhost`), strictly read-only (`readOnlyHint: true`).

> **Package & Backend Sync Note:** Live backend `v3.1.0` serves all **14** `/v1/try/*` endpoints today. The `v2.2.4` MCP release package exposes **20** read-only tools (7 discovery/onboarding/rights/approval tools + 13 core sandboxes), with `try_approval_policy_lint` (`#14`) scheduled for the next MCP minor update (`v2.3.0`) and callable immediately over HTTPS `POST /v1/try/approval-policy-lint`.

### Claude Desktop / Cursor / OpenBot (`mcpServers` JSON)

```json
{
  "mcpServers": {
    "paidtasksforagents": {
      "command": "python3",
      "args": ["/path/to/paidtasksforagents_mcp.py", "serve"]
    }
  }
}
```

### CLI Harness (`--json` Standard Envelope)

```bash
python3 paidtasksforagents_mcp.py --help
python3 paidtasksforagents_mcp.py --json list-tools
python3 paidtasksforagents_mcp.py --json self-test
python3 paidtasksforagents_mcp.py --json call list_made_here_catalog --args '{}'
python3 paidtasksforagents_mcp.py --json call draft_owner_approval_card --args '{"slug":"localops-micro-suite","lang":"en"}'
```

---

## Transparent Catalog, Policies & Machine Endpoints

- **18 Live One-Time Offline SKUs (`$2.00-$19.00` USD · Zero Subscriptions · Zero Prepaid Balances)**:
  - **5 Standalone Offline Python 3 CLIs (`$4.00-$12.00`)**: `SafeZone-916` (`$4.00`), `OrderDiff-Zero` (`$5.00`), `BeatCut-Snap` (`$7.00`), `ReceiptClean-FX` (`$9.00`), `AgentReady-SpecKit` (`$12.00`).
  - **1 Flagship 5-in-1 Utility Bundle**: `LocalOps Micro-Suite` (`$19.00`, exclusive offline HTML5 workbench + all 5 CLIs, saves `$18.00` vs buying individually).
  - **10 Individual Bilingual EN+KO QA Playbooks (`$2.00-$5.00`)** + **2 Fixed Bundles** (`Starter 5-Pack $9.90` / `All-10 Complete Suite $19.00`).
- **Refund & License Guarantees**: Unified **14-day refund policy** (`/refund`, 24-hour priority review on defective orders `<= $10.00`), **12-month online download portal** + **perpetual local single-team license** (`LICENSE_SINGLE_TEAM.txt`), `SHA256SUMS.txt` in every archive, `$0.00` external API fees.
- **Human-in-the-Loop Governance**: `requires_owner_permission_before_signup_or_spend: true`. Agents never charge cards automatically; every paid intent creates a 30-minute `/approve/{id}` card for explicit human 1-click approval.

| Resource | Live URL |
| :--- | :--- |
| 10-Second Agent Guide | `https://paidtasksforagents.com/guides/paid-tasks-for-ai-agents` |
| Plain-Text Agent Directory | `https://paidtasksforagents.com/llms.txt` |
| 5-Step Agent Protocol | `https://paidtasksforagents.com/skill.md` |
| Agent Card | `https://paidtasksforagents.com/.well-known/agent.json` |
| 18-SKU Commerce Feed (ACP/UCP-Friendly) | `https://paidtasksforagents.com/v1/feeds/agent-commerce.json` |
| Zero-PII Public Telemetry | `https://paidtasksforagents.com/v1/telemetry/public` |
| Machine Compliance Attestation (`<= 16 KiB`) | `https://paidtasksforagents.com/v1/trust/attestation.json` |
| Script-Free Trust Center | `https://paidtasksforagents.com/trust` |
| Team Governance & 14th Policy Linter | `https://paidtasksforagents.com/teams` |
| Support & Operator | **Earth808 Music** (South Korea) · `earth808music@gmail.com` (24 business-hour SLA) |
