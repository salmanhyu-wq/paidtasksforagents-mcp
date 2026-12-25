#!/usr/bin/env python3
"""Automated unit, protocol (stdio JSON-RPC 2.0), security, and forbidden-word tests for paidtasksforagents_mcp.py."""

from __future__ import annotations

from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from pathlib import Path
import re
import subprocess
import sys
import threading
import unittest

HERE = Path(__file__).resolve().parent
SERVER_SCRIPT = HERE / "paidtasksforagents_mcp.py"

FORBIDDEN_WORDS = (
    "MI레인",
    "MIRAIN",
    "미레인",
    "미래인",
    "암호화폐",
    "코인",
    "토큰",
    "상장",
    "환전",
    "출금",
    "crypto",
    "token",
    "exchange",
    "listing",
    "cashout",
    "가상자산",
    "블록체인",
    "현금정산",
    "내부 봇",
    "국책",
    "paypal",
)


def run_cli(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SERVER_SCRIPT), *args],
        text=True,
        capture_output=True,
        timeout=20,
        check=False,
    )


class TestPaidTasksForAgentsMCP(unittest.TestCase):
    def test_zero_forbidden_words_in_source_and_readme(self) -> None:
        for path in (SERVER_SCRIPT, HERE / "README.md"):
            text = path.read_text(encoding="utf-8")
            for word in FORBIDDEN_WORDS:
                self.assertIsNone(
                    re.search(re.escape(word), text, flags=re.IGNORECASE),
                    f"Forbidden word '{word}' detected in {path.name}",
                )

    def test_cli_list_tools_json_envelope(self) -> None:
        proc = run_cli("--json", "list-tools")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        env = json.loads(proc.stdout)
        self.assertTrue(env["ok"])
        self.assertEqual(env["command"], "list-tools")
        self.assertTrue(env["dry_run"])
        names = [t["name"] for t in env["data"]["tools"]]
        self.assertEqual(len(names), 7)
        self.assertIn("demo_check_order_packing", names)
        self.assertIn("draft_owner_approval_card", names)

    def test_cli_ssrf_origin_rejected(self) -> None:
        proc = run_cli("--origin", "https://evil.example.com", "--json", "list-tools")
        self.assertEqual(proc.returncode, 1)
        env = json.loads(proc.stdout)
        self.assertFalse(env["ok"])
        self.assertIn("allowlist", env["error"])

    def test_cli_self_test(self) -> None:
        proc = run_cli("--origin", "http://127.0.0.1:9", "--json", "self-test")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        env = json.loads(proc.stdout)
        self.assertTrue(env["ok"])
        data = env["data"]
        self.assertEqual(data["order_demo_issues"], 4)
        self.assertEqual(data["safezone_demo_violations"], 2)
        self.assertEqual(data["breakeven_price"], "15.37")
        self.assertTrue(data["planned_is_loss"])
        self.assertEqual(data["approval_card_mode"], "preview_only")

    def test_stdio_mcp_ndjson_roundtrip(self) -> None:
        requests = [
            {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2024-11-05"}},
            {"jsonrpc": "2.0", "method": "notifications/initialized"},
            {"jsonrpc": "2.0", "id": 2, "method": "ping"},
            {"jsonrpc": "2.0", "id": 3, "method": "tools/list"},
            {
                "jsonrpc": "2.0",
                "id": 4,
                "method": "tools/call",
                "params": {
                    "name": "demo_check_order_packing",
                    "arguments": {
                        "orders": [
                            {"row_id": "r1", "order_id": "A1", "sku": "007", "qty": 2, "status": "paid"},
                            {"row_id": "r2", "order_id": "A2", "sku": "X1", "qty": 1, "status": "cancelled"},
                        ],
                        "packing_list": [
                            {"row_id": "p1", "order_id": "A1", "sku": "7", "qty": 2},
                            {"row_id": "p2", "order_id": "A2", "sku": "X1", "qty": 1},
                            {"row_id": "p3", "order_id": "A2", "sku": "X1", "qty": 1},
                        ],
                    },
                },
            },
            {
                "jsonrpc": "2.0",
                "id": 5,
                "method": "tools/call",
                "params": {
                    "name": "draft_owner_approval_card",
                    "arguments": {"slug": "platform-fee-breakeven", "lang": "ko", "demo_finding": "적자 가격 1건 적출"},
                },
            },
        ]
        stdin_payload = "\n".join(json.dumps(r, ensure_ascii=False) for r in requests) + "\n"
        proc = subprocess.run(
            [sys.executable, str(SERVER_SCRIPT), "--origin", "http://127.0.0.1:9", "serve"],
            input=stdin_payload,
            text=True,
            capture_output=True,
            timeout=20,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        replies = [json.loads(line) for line in proc.stdout.strip().splitlines()]
        self.assertEqual([r["id"] for r in replies], [1, 2, 3, 4, 5])
        self.assertEqual(len(replies[2]["result"]["tools"]), 7)
        order_out = json.loads(replies[3]["result"]["content"][0]["text"])
        error_types = {i["error_type"] for i in order_out["issues"]}
        self.assertEqual(error_types, {"LEADING_ZERO_LOST", "MISSING_DISPATCH", "CANCELLED_PACKED", "DUPLICATE_PACK"})
        card_out = json.loads(replies[4]["result"]["content"][0]["text"])
        self.assertIn("$3.00 USD", card_out["card_text"])
        for word in FORBIDDEN_WORDS:
            self.assertNotIn(word.lower(), card_out["card_text"].lower())

    def test_stdio_mcp_content_length_framing(self) -> None:
        req = json.dumps({"jsonrpc": "2.0", "id": 99, "method": "ping"}).encode("utf-8")
        framed = f"Content-Length: {len(req)}\r\n\r\n".encode("ascii") + req
        proc = subprocess.run(
            [sys.executable, str(SERVER_SCRIPT), "--origin", "http://127.0.0.1:9", "serve"],
            input=framed,
            capture_output=True,
            timeout=20,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr.decode("utf-8", errors="replace"))
        self.assertTrue(proc.stdout.startswith(b"Content-Length:"))
        _, body = proc.stdout.split(b"\r\n\r\n", 1)
        parsed = json.loads(body.decode("utf-8"))
        self.assertEqual(parsed, {"jsonrpc": "2.0", "id": 99, "result": {}})

    def test_live_schema_manifest_int_and_catalog_items(self) -> None:
        class MockHandler(BaseHTTPRequestHandler):
            def do_GET(self) -> None:  # noqa: N802
                if self.path == "/.well-known/agent-market.json":
                    body = json.dumps(
                        {
                            "name": "Paid Tasks for Agents",
                            "currency": "USD",
                            "products": 10,
                            "checkout_open": False,
                            "links": {"catalog": "/v1/direct-sales/catalog"},
                        }
                    ).encode("utf-8")
                elif self.path == "/v1/direct-sales/catalog":
                    body = json.dumps(
                        {
                            "currency": "USD",
                            "items": [
                                {
                                    "slug": "order-pack-diff-check",
                                    "title_en": "Check orders against packing lists",
                                    "usd_price": "2.00",
                                    "language": "en",
                                }
                            ],
                        }
                    ).encode("utf-8")
                else:
                    self.send_response(404)
                    self.end_headers()
                    return
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Language", "en")
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, format: str, *args: object) -> None:  # noqa: A002
                return

        server = HTTPServer(("127.0.0.1", 0), MockHandler)
        port = server.server_address[1]
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            origin = f"http://127.0.0.1:{port}"
            proc = run_cli("--origin", origin, "--json", "call", "list_made_here_catalog", "--args", "{}")
            self.assertEqual(proc.returncode, 0, proc.stderr)
            env = json.loads(proc.stdout)
            self.assertTrue(env["ok"])
            self.assertEqual(env["data"]["source"], "live_remote")
            self.assertEqual(env["data"]["product_count"], 1)
            self.assertEqual(env["data"]["products"][0]["slug"], "order-pack-diff-check")

            card = run_cli(
                "--origin",
                origin,
                "--json",
                "call",
                "draft_owner_approval_card",
                "--args",
                '{"slug":"order-pack-diff-check","lang":"en"}',
            )
            self.assertEqual(card.returncode, 0, card.stderr)
            card_env = json.loads(card.stdout)
            self.assertTrue(card_env["ok"])
            self.assertIn("English full edition", card_env["data"]["card_text"])
        finally:
            server.shutdown()
            server.server_close()


if __name__ == "__main__":
    unittest.main(verbosity=2)
