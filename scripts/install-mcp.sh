#!/usr/bin/env bash
# Install aserranoni/org-roam-mcp at a pinned commit into its own virtualenv.
set -euo pipefail

repo=https://github.com/aserranoni/org-roam-mcp.git
commit=e526327a023f032b1c252cadd829968d8a1e5358
dir=${ORG_ROAM_MCP_DIR:-$HOME/.local/share/org-roam-mcp}

if [ ! -d "$dir/.git" ]; then
  git clone --quiet "$repo" "$dir"
else
  git -C "$dir" fetch --quiet origin
fi
git -C "$dir" checkout --quiet --detach "$commit"
[ -x "$dir/.venv/bin/python" ] || uv venv --quiet --python 3.12 "$dir/.venv"
uv pip install --quiet --python "$dir/.venv/bin/python" \
  --constraint "$(cd "$(dirname "$0")" && pwd)/mcp-constraints.txt" "$dir"
"$dir/.venv/bin/python" -c 'import org_roam_mcp.server'
echo "Installed org-roam-mcp ${commit:0:7} in $dir"
