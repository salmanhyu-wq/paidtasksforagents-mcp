#!/usr/bin/env python3
import hashlib, json, subprocess, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MCP_PY = ROOT / "paidtasksforagents_mcp.py"


class TestPaidTasksForAgentsMCPv224CI(unittest.TestCase):
    def _run(self, *args):
        res = subprocess.run(
            [sys.executable, "-B", str(MCP_PY), *args],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            timeout=30,
        )
        self.assertEqual(res.returncode, 0, f"cmd={args} stderr={res.stderr} stdout={res.stdout}")
        return json.loads(res.stdout)

    def test_list_tools_20_readonly(self):
        out = self._run("--json", "list-tools")
        self.assertTrue(out.get("ok"))
        tools = out["data"]["tools"]
        self.assertEqual(len(tools), 20)
        for t in tools:
            self.assertTrue(t["annotations"]["readOnlyHint"], t["name"])
            self.assertFalse(t["annotations"].get("destructiveHint", False), t["name"])

    def test_self_test_passes(self):
        out = self._run("--json", "self-test")
        self.assertTrue(out.get("ok"))

    def test_draft_owner_approval_card_clean_identity(self):
        out = self._run(
            "--json", "call", "draft_owner_approval_card",
            "--args", json.dumps({"slug": "localops-micro-suite", "lang": "en"})
        )
        self.assertTrue(out.get("ok"))
        blob = json.dumps(out)
        self.assertIn("Earth808 Music", blob)
        self.assertIn("earth808music@gmail.com", blob)
        self.assertNotIn("${SELLER_LEGAL_NAME}", blob)
        self.assertNotIn("${SUPPORT_EMAIL}", blob)

    def test_demo_probes_deterministic(self):
        out = self._run(
            "--json", "call", "demo_check_order_packing",
            "--args", json.dumps({
                "orders": [{"order_id": "ORD-1", "sku": "00412", "qty": 2, "status": "paid"}],
                "packing_list": [{"order_id": "ORD-1", "sku": "412", "qty": 2}]
            })
        )
        self.assertTrue(out.get("ok"))

    def test_server_and_manifest_valid(self):
        srv = json.loads((ROOT / "server.json").read_text(encoding="utf-8"))
        man = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(srv["version"], "2.2.4")
        self.assertEqual(man["version"], "2.2.4")
        self.assertLessEqual(len(srv["description"]), 100)
        self.assertRegex(srv["packages"][0]["fileSha256"], r"^[a-f0-9]{64}$")
        self.assertIn("<!-- mcp-name: io.github.salmanhyu-wq/paidtasksforagents-mcp -->",
                      (ROOT / "README.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
