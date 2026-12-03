import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "skills/org-roam-project-mapper/scripts"))
import roam  # noqa: E402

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

    def test_unknown_space_exits(self):
        with self.assertRaises(SystemExit):
            roam.get_space("missing")


if __name__ == "__main__":
    unittest.main()
