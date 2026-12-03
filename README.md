# claude-org-roam

A Claude Code plugin that keeps standalone, per-project knowledge vaults in Org-roam.

| Path | What it is |
|---|---|
| `skills/org-roam-project-mapper/` | The skill, and `scripts/roam.py` (list spaces, sync, check references) |
| `scripts/install-mcp.sh` | Installs [org-roam-mcp](https://github.com/aserranoni/org-roam-mcp) at a pinned commit |
| `scripts/add-space.sh` | Registers one space's MCP server in Claude Code |
| `doom/org-roam-spaces.el` | `M-x my/org-roam-switch` for Doom Emacs |
| `spaces.example.json` | Template for the local space config |

## Requirements

Emacs with org-roam and a running server (`emacsclient`), `git`, `uv`, Python 3 and
Claude Code.

## Setup

1. Describe your spaces. This file stays on your machine; do not commit it.

   ```sh
   mkdir -p ~/.config/claude-org-roam
   cp spaces.example.json ~/.config/claude-org-roam/spaces.json
   ```

2. Install the MCP server and register each space:

   ```sh
   scripts/install-mcp.sh
   scripts/add-space.sh personal user
   scripts/add-space.sh work local    # run from the project that may use it
   ```

3. Install the skill, one of:

   ```sh
   # as a plugin
   claude plugin marketplace add RockyMeadow/claude-org-roam
   claude plugin install org-roam@claude-org-roam

   # or linked to a clone, so edits apply directly
   ln -s "$PWD/skills/org-roam-project-mapper" ~/.claude/skills/org-roam-project-mapper
   ```

4. Optional: load `doom/org-roam-spaces.el` from your Doom config.

## Notes

- The MCP server's `update_node` replaces the whole file, including the node ID. The
  skill forbids it.
- `ORG_ROAM_SPACES` overrides the config path; `ORG_ROAM_MCP_DIR` the MCP install path.

## Tests

```sh
python3 -m unittest discover -s tests
claude plugin validate .
```
