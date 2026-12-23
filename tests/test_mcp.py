import json
import unittest

from agent_toolkit import mcp
from agent_toolkit.errors import UsageError

STDIO = {
    "description": "GitHub issues and pull requests.",
    "command": "npx",
    "args": ["-y", "@modelcontextprotocol/server-github"],
    "env": {"GITHUB_PERSONAL_ACCESS_TOKEN": "GITHUB_TOKEN"},
}
HTTP = {
    "description": "Team documentation search.",
    "url": "https://docs.example.com/mcp",
    "headers": {"Authorization": "Bearer ${DOCS_TOKEN}"},
}


def servers(**definitions):
    return {"servers": definitions}


class Format(unittest.TestCase):
    def assert_ok(self, data):
        self.assertEqual(mcp.problems(data), [])

    def assert_problem(self, data, server, *fragments):
        found = mcp.problems(data)
        matching = [m for s, m in found if s == server and all(f in m for f in fragments)]
        self.assertTrue(matching, f"no problem for {server!r} with {fragments} in {found}")

    def test_valid_servers(self):
        self.assert_ok(servers(github=STDIO, docs=HTTP))
        self.assert_ok(servers())
        self.assert_ok(servers(minimal={"description": "A server.", "command": "server-bin"}))

    def test_top_level_shape(self):
        for data in ([], {"servers": []}, {}, {"servers": {}, "extra": 1}):
            with self.subTest(data=data):
                self.assertTrue(mcp.problems(data))

    def test_invalid_name(self):
        self.assert_problem(servers(GitHub=STDIO), "GitHub", "name")

    def test_description_required(self):
        definition = {k: v for k, v in STDIO.items() if k != "description"}
        self.assert_problem(servers(github=definition), "github", "description")

    def test_unknown_key(self):
        self.assert_problem(servers(github=dict(STDIO, timeout=10)), "github", "timeout")

    def test_exactly_one_transport(self):
        self.assert_problem(servers(both=dict(STDIO, url="https://x.example/mcp")), "both", "command", "url")
        self.assert_problem(servers(neither={"description": "Nothing."}), "neither", "command", "url")

    def test_stdio_fields(self):
        self.assert_problem(servers(s=dict(STDIO, command="")), "s", "command")
        self.assert_problem(servers(s=dict(STDIO, args="-y")), "s", "args")
        self.assert_problem(servers(s=dict(STDIO, args=["-y", 3])), "s", "args")
        self.assert_problem(servers(s=dict(STDIO, headers={})), "s", "headers")

    def test_env_names_only(self):
        self.assert_problem(servers(s=dict(STDIO, env={"TOKEN": "abc123"})), "s", "environment variable")
        self.assert_problem(servers(s=dict(STDIO, env={"TOKEN": "${TOKEN}"})), "s", "environment variable")
        self.assert_problem(servers(s=dict(STDIO, env={"bad-name": "TOKEN"})), "s", "bad-name")
        self.assert_problem(servers(s=dict(STDIO, env=["TOKEN"])), "s", "env")

    def test_http_fields(self):
        self.assert_problem(servers(h=dict(HTTP, url="http://docs.example.com/mcp")), "h", "https://")
        self.assert_ok(servers(h=dict(HTTP, url="http://localhost:8080/mcp")))
        self.assert_ok(servers(h=dict(HTTP, url="http://127.0.0.1:8080/mcp")))
        self.assert_problem(servers(h=dict(HTTP, args=["x"])), "h", "args")
        self.assert_problem(servers(h=dict(HTTP, env={"A": "B"})), "h", "env")

    def test_header_values_reference_a_variable(self):
        self.assert_ok(servers(h=dict(HTTP, headers={"X-Api-Key": "${API_KEY}"})))
        self.assert_problem(servers(h=dict(HTTP, headers={"Authorization": "Bearer abc123"})), "h",
                            "environment variable")
        self.assert_problem(servers(h=dict(HTTP, headers={"Authorization": "Bearer ${A} ${B}"})), "h",
                            "environment variable")

    def test_dollar_must_start_a_braced_reference(self):
        self.assert_ok(servers(s=dict(STDIO, args=["${HOME}/data", "${PORT:-8080}"])))
        self.assert_problem(servers(s=dict(STDIO, args=["$HOME/data"])), "s", "${HOME}")
        self.assert_problem(servers(s=dict(STDIO, command="$TOOL")), "s", "${TOOL}")
        self.assert_problem(servers(h=dict(HTTP, url="https://x.example/$PATH")), "h", "${PATH}")
        self.assert_problem(servers(s=dict(STDIO, args=["${not valid}"])), "s", "$")


class Secrets(unittest.TestCase):
    def test_token_like_strings(self):
        for value in ("--token=ghp_abcdefghijklmnop1234", "github_pat_11ABCDEF", "sk-proj-abc123", "xoxb-1234-5678",
                      "AKIAIOSFODNN7EXAMPLE", "AIzaSyA-1234567890", "-----BEGIN PRIVATE KEY-----"):
            with self.subTest(value=value):
                found = mcp.problems(servers(s=dict(STDIO, args=[value])))
                self.assertTrue(any(s == "s" and "secret" in m for s, m in found), found)

    def test_secrets_in_url_and_command(self):
        found = mcp.problems(servers(h=dict(HTTP, url="https://x.example/mcp?key=sk-abc123")))
        self.assertTrue(any("secret" in m for _, m in found), found)

    def test_ordinary_strings_pass(self):
        self.assertEqual(mcp.problems(servers(s=dict(STDIO, args=["--skip-tls", "task-runner", "AKIA"]))), [])


class Load(unittest.TestCase):
    def test_load_returns_definitions(self):
        loaded = mcp.load(json.dumps(servers(github=STDIO)), "mcp/servers.json")
        self.assertEqual(loaded, {"github": STDIO})

    def test_load_refuses_invalid_json(self):
        with self.assertRaises(UsageError) as caught:
            mcp.load("{", "mcp/servers.json")
        self.assertIn("mcp/servers.json", str(caught.exception))

    def test_load_refuses_rule_violations(self):
        with self.assertRaises(UsageError) as caught:
            mcp.load(json.dumps(servers(github=dict(STDIO, env={"T": "abc"}))), "mcp/servers.json")
        self.assertIn("github", str(caught.exception))


class Render(unittest.TestCase):
    def test_stdio_entry(self):
        self.assertEqual(mcp.entry(STDIO), {
            "type": "stdio",
            "command": "npx",
            "args": ["-y", "@modelcontextprotocol/server-github"],
            "env": {"GITHUB_PERSONAL_ACCESS_TOKEN": "${GITHUB_TOKEN}"},
        })

    def test_http_entry(self):
        self.assertEqual(mcp.entry(HTTP), {
            "type": "http",
            "url": "https://docs.example.com/mcp",
            "headers": {"Authorization": "Bearer ${DOCS_TOKEN}"},
        })

    def test_empty_optional_fields_left_out(self):
        self.assertEqual(mcp.entry({"description": "x", "command": "bin", "args": [], "env": {}}),
                         {"type": "stdio", "command": "bin"})
        self.assertEqual(mcp.entry({"description": "x", "url": "https://x.example/mcp", "headers": {}}),
                         {"type": "http", "url": "https://x.example/mcp"})

    def test_hash_ignores_key_order_and_spacing(self):
        a = {"type": "stdio", "command": "bin", "args": ["x"]}
        b = json.loads('{ "args": [ "x" ], "command": "bin", "type": "stdio" }')
        self.assertEqual(mcp.entry_hash(a), mcp.entry_hash(b))
        self.assertTrue(mcp.entry_hash(a).startswith("sha256:"))
        self.assertNotEqual(mcp.entry_hash(a), mcp.entry_hash(dict(a, args=["y"])))


if __name__ == "__main__":
    unittest.main()
