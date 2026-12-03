#!/usr/bin/env python3
"""Helpers for the org-roam-project-mapper skill (standard library only)."""

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

DEFAULT_CONFIG = "~/.config/claude-org-roam/spaces.json"

# Likely references to something outside the vault that is not a permalink.
EXTERNAL = re.compile(
    r"\[\[file:|~/|/Users/|/home/|(?:blob|tree)/(?![0-9a-f]{40})|\blatest\b"
    r"|(?<![\w/.:-])[\w./-]+\.(?:md|org|py|tsx?|ya?ml|json|pdf|pptx|xlsx|docx)\b"
    r"(?![^\[\]]*\]\])"
)


def load_spaces():
    path = Path(os.environ.get("ORG_ROAM_SPACES", DEFAULT_CONFIG)).expanduser()
    if not path.is_file():
        sys.exit(f"No space config at {path}. Copy spaces.example.json there and edit it.")
    return json.loads(path.read_text(encoding="utf-8"))["spaces"]


def get_space(name):
    spaces = load_spaces()
    if name not in spaces:
        sys.exit(f"Unknown space {name!r}. Known: {', '.join(spaces)}")
    return spaces[name]


def sync_elisp(space):
    # Both variables are always bound together, or one space overwrites another's database.
    notes = json.dumps(os.path.expanduser(space["notes"]), ensure_ascii=False)
    db = json.dumps(os.path.expanduser(space["db"]), ensure_ascii=False)
    return (
        "(progn (require 'org-roam)"
        f" (let ((org-roam-directory (file-truename (file-name-as-directory {notes})))"
        f" (org-roam-db-location {db}))"
        # Buffers left stale by outside edits would otherwise be indexed instead of the files.
        " (dolist (b (buffer-list))"
        " (let ((f (buffer-file-name b)))"
        " (when (and f (file-in-directory-p f org-roam-directory)"
        " (not (buffer-modified-p b)) (file-exists-p f)"
        " (not (verify-visited-file-modtime b)))"
        " (with-current-buffer b (revert-buffer t t t)))))"
        " (org-roam-db-sync))"
        " (when (and (bound-and-true-p org-roam-ui-mode)"
        " (bound-and-true-p org-roam-ui-ws-socket))"
        " (ignore-errors (org-roam-ui--send-graphdata))))"
    )


def find_external(paths):
    hits = []
    for path in paths:
        lines = Path(path).read_text(encoding="utf-8").splitlines()
        hits += [(path, n, line) for n, line in enumerate(lines, 1) if EXTERNAL.search(line)]
    return hits


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("spaces", help="print the configured spaces")
    commands.add_parser("sync", help="sync one space through emacsclient").add_argument("space")
    commands.add_parser("check", help="list likely external references").add_argument(
        "files", nargs="+"
    )
    args = parser.parse_args(argv)

    if args.command == "spaces":
        print(json.dumps(load_spaces(), indent=2, ensure_ascii=False))
        return 0
    if args.command == "sync":
        return subprocess.run(["emacsclient", "-e", sync_elisp(get_space(args.space))]).returncode
    hits = find_external(args.files)
    for path, number, line in hits:
        print(f"{path}:{number}: {line}")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main())
