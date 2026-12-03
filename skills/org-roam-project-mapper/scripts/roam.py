#!/usr/bin/env python3
"""Helpers for the org-roam-project-mapper skill (standard library only)."""

import argparse
import json
import os
import re
import shlex
import subprocess
import sys
from pathlib import Path

DEFAULT_CONFIG = "~/.config/org-roam-agent-skill/spaces.json"
DEFAULT_MCP_DIR = "~/.local/share/org-roam-mcp"
AGENTS = ("claude", "codex", "cursor", "opencode")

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


def mcp_snippet(agent, space, scope="project"):
    """How to register one space's MCP server in an agent. Printed only, never written."""
    root = Path(os.environ.get("ORG_ROAM_MCP_DIR", DEFAULT_MCP_DIR)).expanduser()
    python = str(root / ".venv/bin/python")
    args = ["-m", "org_roam_mcp.server"]
    env = {
        "ORG_ROAM_DIR": os.path.expanduser(space["notes"]),
        "ORG_ROAM_DB_PATH": os.path.expanduser(space["db"]),
    }
    name = space["mcp_server"]
    project = scope == "project"
    warning = "\nThe file holds paths from this machine: do not commit it." if project else ""

    if agent == "claude":
        command = ["claude", "mcp", "add", name, "--scope", "local" if project else "user"]
        for key, value in env.items():
            command += ["--env", f"{key}={value}"]
        where = "Run from the project directory:" if project else "Run:"
        return f"{where}\n\n{shlex.join([*command, '--', python, *args])}"
    if agent == "codex":
        if not project:
            command = ["codex", "mcp", "add", name]
            for key, value in env.items():
                command += ["--env", f"{key}={value}"]
            return f"Run:\n\n{shlex.join([*command, '--', python, *args])}"
        # A JSON string or list of strings is also valid TOML.
        lines = [
            f"[mcp_servers.{json.dumps(name)}]",
            f"command = {json.dumps(python, ensure_ascii=False)}",
            f"args = {json.dumps(args)}",
            "",
            f"[mcp_servers.{json.dumps(name)}.env]",
            *(f"{k} = {json.dumps(v, ensure_ascii=False)}" for k, v in env.items()),
        ]
        where = "Add to .codex/config.toml in the project (Codex reads it for trusted projects):"
        return "\n".join([where, "", *lines]) + warning
    if agent == "cursor":
        path = ".cursor/mcp.json in the project" if project else "~/.cursor/mcp.json"
        server = {"type": "stdio", "command": python, "args": args, "env": env}
        config = {"mcpServers": {name: server}}
        note = ""
    else:
        path = "opencode.json in the project" if project else "~/.config/opencode/opencode.json"
        server = {"type": "local", "command": [python, *args], "environment": env}
        config = {"mcp": {"servers": {name: server}}}
        note = '\nOlder OpenCode configs list servers directly under "mcp": follow your file.'
    body = json.dumps(config, indent=2, ensure_ascii=False)
    return f"Merge into {path}:\n\n{body}{note}{warning}"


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
    mcp = commands.add_parser("mcp", help="print how to register a space's MCP server")
    mcp.add_argument("agent", choices=AGENTS)
    mcp.add_argument("space")
    mcp.add_argument(
        "--scope",
        choices=("project", "user"),
        default="project",
        help="project (default) keeps the space out of other projects",
    )
    args = parser.parse_args(argv)

    if args.command == "spaces":
        print(json.dumps(load_spaces(), indent=2, ensure_ascii=False))
        return 0
    if args.command == "mcp":
        print(mcp_snippet(args.agent, get_space(args.space), args.scope))
        return 0
    if args.command == "sync":
        return subprocess.run(["emacsclient", "-e", sync_elisp(get_space(args.space))]).returncode
    hits = find_external(args.files)
    for path, number, line in hits:
        print(f"{path}:{number}: {line}")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main())
