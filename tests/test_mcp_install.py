"""install and check with MCP servers (.mcp.json is shared with the consumer's own servers)."""

import json
import unittest

from agent_toolkit.mcp import entry_hash
from tests.consumer import TOOLKIT_V1, ConsumerCase
from tests.fixtures import skill_md

SERVERS = {
    "servers": {
        "github": {
            "description": "GitHub issues and pull requests.",
            "command": "npx",
            "args": ["-y", "server-github"],
            "env": {"GITHUB_PERSONAL_ACCESS_TOKEN": "GITHUB_TOKEN"},
        },
        "docs": {"description": "Docs search.", "url": "https://docs.example.com/mcp",
                 "headers": {"Authorization": "Bearer ${DOCS_TOKEN}"}},
    }
}
GITHUB = {"type": "stdio", "command": "npx", "args": ["-y", "server-github"],
          "env": {"GITHUB_PERSONAL_ACCESS_TOKEN": "${GITHUB_TOKEN}"}}
DOCS = {"type": "http", "url": "https://docs.example.com/mcp", "headers": {"Authorization": "Bearer ${DOCS_TOKEN}"}}
LOCAL_DB = {"command": "./bin/db-server", "args": ["--port", "5432"]}


def servers_json(data=SERVERS):
    return json.dumps(data, indent=2) + "\n"


def mcp_json(servers, **other):
    return json.dumps(dict(other, mcpServers=servers), indent=2) + "\n"


class McpCase(ConsumerCase):
    def setUp(self):
        super().setUp()
        self.toolkit.commit({"mcp/servers.json": servers_json()}, "mcp servers")
        self.toolkit.git("tag", "-f", "v1.0.0")

    def consumer(self, files=None, **manifest):
        manifest.setdefault("mcp", ["github"])
        return super().consumer(files, **manifest)

    def read_mcp(self, root):
        return json.loads((root / ".mcp.json").read_text(encoding="utf-8"))

    def lock(self, root):
        return json.loads((root / ".agents/toolkit.lock.json").read_text(encoding="utf-8"))

    def release_v2(self):
        data = json.loads(servers_json())
        data["servers"]["github"]["args"] = ["-y", "server-github@2"]
        self.toolkit.commit({"mcp/servers.json": servers_json(data)}, "v2", tag="v2.0.0")

    def check(self, root, expect):
        code, out, err = self.run_cli(root, "check")
        self.assertEqual(code, expect, out + err)
        return out + err


class Install(McpCase):
    def test_creates_mcp_json(self):
        root = self.consumer()
        out, _ = self.install(root)
        self.assertEqual((root / ".mcp.json").read_text(encoding="utf-8"), mcp_json({"github": GITHUB}))
        self.assertEqual(self.lock(root)["mcpServers"], {"github": entry_hash(GITHUB)})
        self.assertIn('add MCP server "github" to .mcp.json', out)
        self.assertIn("create .mcp.json", out)

    def test_http_server(self):
        root = self.consumer(mcp=["docs", "github"])
        self.install(root)
        self.assertEqual(self.read_mcp(root)["mcpServers"], {"docs": DOCS, "github": GITHUB})

    def test_merges_with_consumer_servers_and_keys(self):
        root = self.consumer({".mcp.json": mcp_json({"local-db": LOCAL_DB}, note="ours")})
        self.install(root)
        data = self.read_mcp(root)
        self.assertEqual(list(data["mcpServers"]), ["local-db", "github"])
        self.assertEqual(data["mcpServers"]["local-db"], LOCAL_DB)
        self.assertEqual(data["note"], "ours")
        self.assertEqual(sorted(self.lock(root)["mcpServers"]), ["github"])

    def test_keeps_crlf(self):
        root = self.consumer({".mcp.json": mcp_json({"local-db": LOCAL_DB}).replace("\n", "\r\n")})
        self.install(root)
        raw = (root / ".mcp.json").read_bytes()
        self.assertIn(b"\r\n", raw)
        self.assertNotIn(b"\n", raw.replace(b"\r\n", b""))

    def test_keeps_utf8_bom(self):
        root = self.consumer({".mcp.json": "\ufeff" + mcp_json({"local-db": LOCAL_DB})})
        self.install(root)
        raw = (root / ".mcp.json").read_bytes()
        self.assertTrue(raw.startswith(b"\xef\xbb\xbf"))
        self.assertIn("github", json.loads(raw.decode("utf-8-sig"))["mcpServers"])
        self.check(root, 0)

    def test_second_install_leaves_file_alone(self):
        root = self.consumer({".mcp.json": '{"mcpServers": {"local-db": {"command": "x"}}}'})
        self.install(root)
        before = (root / ".mcp.json").read_bytes()
        out, _ = self.install(root)
        self.assertIn("nothing to change", out)
        self.assertEqual((root / ".mcp.json").read_bytes(), before)

    def test_untouched_when_no_server_selected(self):
        original = '{"mcpServers": {"local-db": {"command": "x"}}}'
        root = self.consumer({".mcp.json": original}, mcp=[])
        self.install(root)
        self.assertEqual((root / ".mcp.json").read_text(encoding="utf-8"), original)
        self.assertNotIn("mcpServers", self.lock(root))

    def test_refuses_consumer_entry_with_same_name(self):
        theirs = mcp_json({"github": {"command": "their-github"}})
        root = self.consumer({".mcp.json": theirs})
        before = self.snapshot(root)
        out, err = self.install(root, expect=1)
        self.assertIn('"github"', out + err)
        self.assertIn("--adopt github", out + err)
        self.assertEqual(self.snapshot(root), before)

    def test_adopt_replaces_and_shows_diff(self):
        root = self.consumer({".mcp.json": mcp_json({"github": {"command": "their-github"}})})
        out, _ = self.install(root, "--adopt", "github")
        self.assertIn("their-github", out)
        self.assertEqual(self.read_mcp(root)["mcpServers"]["github"], GITHUB)
        self.assertIn("github", self.lock(root)["mcpServers"])

    def test_adopt_keeps_the_consumers_skill_of_that_name(self):
        skill = ".claude/skills/github/SKILL.md"
        root = self.consumer({".mcp.json": mcp_json({"github": {"command": "their-github"}}),
                              skill: skill_md("github", body="my own skill\n")})
        before = self.snapshot(root)
        self.install(root, "--adopt", "github")
        self.assertEqual(self.read_mcp(root)["mcpServers"]["github"], GITHUB)
        self.assertEqual(self.snapshot(root).get(skill), before[skill])

    def test_identical_entry_taken_over(self):
        root = self.consumer({".mcp.json": mcp_json({"github": GITHUB})})
        before = (root / ".mcp.json").read_bytes()
        self.install(root)
        self.assertEqual((root / ".mcp.json").read_bytes(), before)
        self.assertEqual(self.lock(root)["mcpServers"], {"github": entry_hash(GITHUB)})

    def test_upgrade_updates_owned_entry(self):
        root = self.consumer({".mcp.json": mcp_json({"local-db": LOCAL_DB})})
        self.install(root)
        self.release_v2()
        self.set_manifest(root, ref="v2.0.0")
        out, _ = self.install(root)
        self.assertIn('update MCP server "github" in .mcp.json', out)
        self.assertEqual(self.read_mcp(root)["mcpServers"]["github"]["args"], ["-y", "server-github@2"])
        self.assertEqual(self.read_mcp(root)["mcpServers"]["local-db"], LOCAL_DB)

    def test_deselect_removes_entry_and_keeps_consumer_servers(self):
        root = self.consumer({".mcp.json": mcp_json({"local-db": LOCAL_DB})})
        self.install(root)
        self.set_manifest(root, mcp=[])
        out, _ = self.install(root)
        self.assertIn('remove MCP server "github" from .mcp.json', out)
        self.assertEqual(self.read_mcp(root)["mcpServers"], {"local-db": LOCAL_DB})
        self.assertNotIn("mcpServers", self.lock(root))

    def test_deselect_last_entry_removes_file(self):
        root = self.consumer()
        self.install(root)
        self.set_manifest(root, mcp=[])
        out, _ = self.install(root)
        self.assertFalse((root / ".mcp.json").exists())
        self.assertIn("remove .mcp.json", out)

    def test_deselect_after_consumer_deleted_entry(self):
        root = self.consumer({".mcp.json": mcp_json({"local-db": LOCAL_DB})})
        self.install(root)
        (root / ".mcp.json").write_text(mcp_json({"local-db": LOCAL_DB}), encoding="utf-8")
        self.set_manifest(root, mcp=[])
        self.install(root)
        self.assertEqual(self.read_mcp(root)["mcpServers"], {"local-db": LOCAL_DB})
        self.assertNotIn("mcpServers", self.lock(root))

    def test_hand_edited_entry_not_updated(self):
        root = self.consumer()
        self.install(root)
        edited = dict(GITHUB, args=["-y", "server-github", "--verbose"])
        (root / ".mcp.json").write_text(mcp_json({"github": edited}), encoding="utf-8")
        self.release_v2()
        self.set_manifest(root, ref="v2.0.0")
        before = self.snapshot(root)
        out, err = self.install(root, expect=1)
        self.assertIn('MCP server "github"', out + err)
        self.assertIn("edited by hand", out + err)
        self.assertEqual(self.snapshot(root), before)

    def test_hand_edited_entry_not_removed(self):
        root = self.consumer()
        self.install(root)
        edited = dict(GITHUB, args=["--verbose"])
        (root / ".mcp.json").write_text(mcp_json({"github": edited}), encoding="utf-8")
        self.set_manifest(root, mcp=[])
        before = self.snapshot(root)
        out, err = self.install(root, expect=1)
        self.assertIn("edited by hand", out + err)
        self.assertEqual(self.snapshot(root), before)

    def test_invalid_mcp_json_refused(self):
        root = self.consumer({".mcp.json": "{not json"})
        before = self.snapshot(root)
        out, err = self.install(root, expect=1)
        self.assertIn(".mcp.json", out + err)
        self.assertIn("by hand", out + err)
        self.assertEqual(self.snapshot(root), before)

    def test_wrong_shape_refused(self):
        root = self.consumer({".mcp.json": '{"mcpServers": []}'})
        out, err = self.install(root, expect=1)
        self.assertIn("mcpServers", out + err)

    def test_dry_run(self):
        root = self.consumer()
        out, _ = self.install(root, "--dry-run")
        self.assertIn('add MCP server "github" to .mcp.json', out)
        self.assertFalse((root / ".mcp.json").exists())

    def test_adopt_unknown_name_still_refused(self):
        root = self.consumer()
        out, err = self.install(root, "--adopt", "docs", expect=2)
        self.assertIn("docs", out + err)


class Check(McpCase):
    def test_clean(self):
        root = self.consumer({".mcp.json": mcp_json({"local-db": LOCAL_DB})})
        self.install(root)
        output = self.check(root, 0)
        self.assertIn("1 MCP server", output)

    def test_edited_entry(self):
        root = self.consumer()
        self.install(root)
        (root / ".mcp.json").write_text(mcp_json({"github": dict(GITHUB, args=["x"])}), encoding="utf-8")
        output = self.check(root, 1)
        self.assertIn('MCP server "github"', output)
        self.assertIn("upstream", output)

    def test_missing_entry(self):
        root = self.consumer()
        self.install(root)
        (root / ".mcp.json").write_text(mcp_json({}), encoding="utf-8")
        output = self.check(root, 1)
        self.assertIn('MCP server "github"', output)

    def test_missing_file(self):
        root = self.consumer()
        self.install(root)
        (root / ".mcp.json").unlink()
        self.assertIn(".mcp.json", self.check(root, 1))

    def test_unreadable_file(self):
        root = self.consumer()
        self.install(root)
        (root / ".mcp.json").write_text("{", encoding="utf-8")
        self.assertIn(".mcp.json", self.check(root, 1))

    def test_consumer_servers_ignored(self):
        root = self.consumer()
        self.install(root)
        (root / ".mcp.json").write_text(mcp_json({"github": GITHUB, "mine": LOCAL_DB}), encoding="utf-8")
        self.check(root, 0)

    def test_crlf_and_reformatting_ignored(self):
        root = self.consumer()
        self.install(root)
        (root / ".mcp.json").write_bytes(json.dumps({"mcpServers": {"github": GITHUB}}).encode() + b"\r\n")
        self.check(root, 0)

    def test_tampered_lock(self):
        root = self.consumer()
        self.install(root)
        path = root / ".agents/toolkit.lock.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        data["mcpServers"]["github"] = "sha256:" + "0" * 64
        path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        self.assertIn("lock", self.check(root, 1))


if __name__ == "__main__":
    unittest.main()
