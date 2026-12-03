#!/usr/bin/env bash
# Register the MCP server of one configured space in Claude Code.
# Usage: add-space.sh <space> [local|user|project]   (default: local)
set -euo pipefail

space=${1:?usage: add-space.sh <space> [scope]}
scope=${2:-local}
root=$(cd "$(dirname "$0")/.." && pwd)
python=${ORG_ROAM_MCP_DIR:-$HOME/.local/share/org-roam-mcp}/.venv/bin/python

values=$(python3 "$root/skills/org-roam-project-mapper/scripts/roam.py" spaces |
  python3 -c '
import json, os, sys
s = json.load(sys.stdin)[sys.argv[1]]
print(s["mcp_server"], os.path.expanduser(s["notes"]), os.path.expanduser(s["db"]), sep="\n")
' "$space")
{ read -r server; read -r notes; read -r db; } <<<"$values"

claude mcp add "$server" --scope "$scope" \
  --env "ORG_ROAM_DIR=$notes" --env "ORG_ROAM_DB_PATH=$db" \
  -- "$python" -m org_roam_mcp.server
