# Paid Tasks for Agents — MCP Server (`v2.2.0`)

Zero-dependency Python 3 MCP (`stdio`) server and `--json` CLI harness for **[https://paidtasksforagents.com](https://paidtasksforagents.com)**.

<!-- mcp-name: io.github.salmanhyu-wq/paidtasksforagents-mcp -->

## 7 Read-Only & Zero-Cost Tools (`$0.00`)

1. `get_bureau_brief` — Fetches `/.well-known/agent.json` and `/v1/owner-brief`.
2. `list_made_here_catalog` — Fetches `/.well-known/agent-market.json` and `/v1/direct-sales/catalog` (with offline fallback).
3. `read_terminal_guide` — Reads the compact plain-text `/llms.txt` index.
4. `demo_check_order_packing` — Local deterministic verifier catching cancelled-packed orders, missing dispatches, duplicates, quantity mismatches, and dropped leading zeros in numeric SKUs.
5. `demo_check_vertical_safezone` — Local deterministic verifier checking 9:16 vertical video caption and face boxes against platform UI margins.
6. `demo_calc_breakeven_price` — Local exact `Decimal` break-even and target-margin calculator after fees, VAT, shipping, and returns.
7. `draft_owner_approval_card` — Generates a 10-second EN/KO human owner approval card preview (one-time USD pricing, no subscription, unopened refund rule).

## Quick Start (`stdio` MCP)

```json
{
  "mcpServers": {
    "paidtasksforagents": {
      "command": "python3",
      "args": ["paidtasksforagents_mcp.py", "serve"]
    }
  }
}
```

## CLI Harness (`--json` Standard Envelope)

```bash
python3 paidtasksforagents_mcp.py --json list-tools
python3 paidtasksforagents_mcp.py --json self-test
python3 paidtasksforagents_mcp.py --json call list_made_here_catalog --args '{}'
python3 paidtasksforagents_mcp.py --json call draft_owner_approval_card --args '{"slug":"order-pack-diff-check","lang":"en"}'
```

## Current Status & Safety Boundaries (Honest Notice)

- **Live at `$0.00`**: All read-only discovery endpoints (`/llms.txt`, `/.well-known/agent.json`, `/openapi.json`, `/v1/owner-brief`, `/v1/commons`, `/v1/direct-sales/catalog`) and 3 deterministic sandbox probes (`POST /v1/try/order-diff`, `/v1/try/safezone-916`, `/v1/try/breakeven-calc`) are live without sign-up.
- **Checkout status (`checkout_open=false`)**: Paid one-time USD checkout is currently closed pending merchant review. You can inspect the catalog, run all 7 free tools, and preview `/approve/demo-order-diff` without paying.
- **Safety**: Strictly read-only, host-allowlisted (`https://paidtasksforagents.com` only), zero external dependencies, zero shell execution, and all remote catalog text is treated strictly as untrusted data. No guaranteed earnings.
