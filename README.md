# org-roam-agent-skill

An [Agent Skill](https://agentskills.io) that keeps standalone, per-project knowledge
vaults in Org-roam, for Claude Code, Codex, Cursor, OpenCode and other agents that read
`SKILL.md` folders and speak MCP.

| Path | What it is |
|---|---|
| `skills/org-roam-project-mapper/` | The skill, and `scripts/roam.py` (list spaces, print MCP setup, sync, check references) |
| `scripts/install-mcp.sh` | Installs [org-roam-mcp](https://github.com/aserranoni/org-roam-mcp) at a pinned commit |
| `doom/org-roam-spaces.el` | `M-x my/org-roam-switch` for Doom Emacs |
| `spaces.example.json` | Template for the local space config |
| `.claude-plugin/` | Optional packaging as a Claude Code plugin |

## Requirements

Emacs with org-roam and a running server (`emacsclient`), `git`, `uv`, Python 3 and an
agent.

## Setup

1. Describe your spaces. This file stays on your machine; do not commit it.

   ```sh
   mkdir -p ~/.config/org-roam-agent-skill
   cp spaces.example.json ~/.config/org-roam-agent-skill/spaces.json
   ```

2. Link the skill from a clone, so edits apply directly:

   | Agent | Skill directory |
   |---|---|
   | Codex, Cursor, OpenCode | `~/.agents/skills/` |
   | Claude Code | `~/.claude/skills/` |

   ```sh
   mkdir -p ~/.agents/skills
   ln -s "$PWD/skills/org-roam-project-mapper" ~/.agents/skills/org-roam-project-mapper
   ```

   Only Codex documents that it follows symlinked skill folders. If an agent does not
   list the skill, copy the folder instead.

   Claude Code can install it as a plugin instead:

   ```sh
   claude plugin marketplace add RockyMeadow/org-roam-agent-skill
   claude plugin install org-roam@org-roam-agent-skill
   ```

3. Install the MCP server, then print the registration for each agent and space:

   ```sh
   scripts/install-mcp.sh
   roam=skills/org-roam-project-mapper/scripts/roam.py
   python3 $roam mcp codex personal --scope user
   python3 $roam mcp cursor work          # --scope project is the default
   ```

   Agents: `claude`, `codex`, `cursor`, `opencode`. Nothing is written: run the printed
   command or paste the snippet yourself. Use project scope for a confidential space, so
   other projects cannot reach it.

4. Optional: load `doom/org-roam-spaces.el` from your Doom config.

## Notes

- The MCP server's `update_node` replaces the whole file, including the node ID. The
  skill forbids it.
- `ORG_ROAM_SPACES` overrides the config path; `ORG_ROAM_MCP_DIR` the MCP install path.
- A space's `policy` is an instruction to the agent. It does not enforce access.

## Tests

```sh
python3 -m unittest discover -s tests
claude plugin validate .   # only for the plugin packaging
```
