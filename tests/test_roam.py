import json
import os
import shlex
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "skills/org-roam-project-mapper/scripts"))
import roam  # noqa: E402

try:
    import tomllib  # Python 3.11+
except ImportError:
    tomllib = None

SHA = "0123456789" * 4


class CheckTest(unittest.TestCase):
    def test_flags_non_permalinks(self):
        for line in (
            "see AGENTS.md here",
            "[[file:foo.org][x]]",
            "https://github.com/a/b/blob/dev/x",
            "=cloud/README.md=",
            "notes in ~/work",
        ):
            self.assertTrue(roam.EXTERNAL.search(line), line)

    def test_accepts_permalinks_and_id_links(self):
        for line in (
            f"[[https://github.com/a/b/blob/{SHA}/cloud/README.md][cloud/README.md]]",
            "[[id:abc][Node Title]]",
            "Money is integer yen.",
        ):
            self.assertIsNone(roam.EXTERNAL.search(line), line)


class SpacesTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        config = Path(self.dir.name) / "spaces.json"
        config.write_text(json.dumps({"spaces": {"a": {"notes": "~/a", "db": "~/a.db"}}}))
        os.environ["ORG_ROAM_SPACES"] = str(config)

    def tearDown(self):
        del os.environ["ORG_ROAM_SPACES"]
        self.dir.cleanup()

    def test_sync_binds_notes_and_database(self):
        elisp = roam.sync_elisp(roam.get_space("a"))
        self.assertIn(f'"{Path.home()}/a"', elisp)
        self.assertIn(f'"{Path.home()}/a.db"', elisp)

    def test_mcp_snippets_parse(self):
        space = {"notes": "~/my notes", "db": "~/a.db", "mcp_server": "org-roam-a"}
        notes = f"{Path.home()}/my notes"

        def body(agent, scope="project"):
            return roam.mcp_snippet(agent, space, scope).split("\n\n", 1)[1]

        for scope, claude_scope in (("project", "local"), ("user", "user")):
            command = shlex.split(body("claude", scope))
            self.assertEqual(command[command.index("--scope") + 1], claude_scope)
            self.assertIn(f"ORG_ROAM_DIR={notes}", command)
        self.assertIn(f"ORG_ROAM_DIR={notes}", shlex.split(body("codex", "user")))

        toml = body("codex").split("\nThe file holds")[0]
        if tomllib:
            server = tomllib.loads(toml)["mcp_servers"]["org-roam-a"]
            self.assertEqual(server["env"]["ORG_ROAM_DIR"], notes)

        decode = json.JSONDecoder().raw_decode
        cursor = decode(body("cursor"))[0]["mcpServers"]["org-roam-a"]
        self.assertEqual(cursor["env"]["ORG_ROAM_DIR"], notes)
        opencode = decode(body("opencode"))[0]["mcp"]["servers"]["org-roam-a"]
        self.assertEqual(opencode["environment"]["ORG_ROAM_DIR"], notes)
        self.assertNotIn("do not commit", roam.mcp_snippet("cursor", space, "user"))

    def test_unknown_space_exits(self):
        with self.assertRaises(SystemExit):
            roam.get_space("missing")


if __name__ == "__main__":
    unittest.main()
