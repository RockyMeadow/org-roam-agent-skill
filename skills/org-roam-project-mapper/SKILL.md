---
name: org-roam-project-mapper
description: Build and maintain a standalone project knowledge vault in the user's Org-roam directory (hub note, architecture, milestones, decisions, research). Use when asked to map a project, record a decision, component or milestone in Org-roam, or update a project map.
---

# Org-roam project mapper

Pick the space by project, before anything else. Never write one project's notes into
another space.

Spaces are defined on this machine in `~/.config/org-roam-agent-skill/spaces.json`. List them
(`scripts/roam.py` is in this skill's base directory):

```sh
python3 <skill-dir>/scripts/roam.py spaces
```

Each space has a notes directory (`notes`), a database (`db`), an MCP server
(`mcp_server`) and a `policy` that you must follow.

Never write secrets or personal data into a node. Before mapping a project that is
confidential or belongs to a client, ask the user which space it may go in. If no space
fits, ask before adding one to the config and registering its MCP server. To get the
registration command or config snippet for your agent (`claude`, `codex`, `cursor`
or `opencode`):

```sh
python3 <skill-dir>/scripts/roam.py mcp <agent> <space>
```

It only prints. Ask the user before changing any agent config.

## Rules

1. **Search before creating.** Call `search_nodes` with the title and with other
   likely wordings, plus the project slug. If a node covers the concept, edit or
   link to it. Never create a duplicate.
2. **One concept, one file.** Each component, milestone, decision or reference is
   its own node.
3. **Mark every note as agent-generated**, in both the drawer and the filetags.
   Each node you create starts with exactly this:

   ```org
   :PROPERTIES:
   :ID:         <uuid>
   :CREATED_BY: ai-agent
   :AGENT_SKILL: org-roam-project-mapper
   :CREATED_AT: [YYYY-MM-DD ddd HH:MM]
   :END:
   #+title: <Node Title>
   #+filetags: :agent:<project-slug>:<category>:
   ```

   - `CREATED_AT`: take it from `LC_ALL=C date '+[%Y-%m-%d %a %H:%M]'`.
   - `<category>`: `hub`, `architecture`, `milestones`, `decisions` or
     `research`. A node under a branch takes that branch's category.
   - `<project-slug>` and `<category>`: lowercase letters, digits and `_` only
     (Org tags do not allow `-`).

   **Existing notes you significantly populate** (a new section or most of the
   text, not just a link) get the same marks. Keep the `:ID:`, title, other
   properties and existing tags; add the three properties and any missing tags.
   If `CREATED_BY` is already there, leave all three properties unchanged.
4. **Hub and spoke.** The hub is `<Project Name> - Project Hub`. It links to four
   branches, named `<Project Name> - <branch>`:
   - `Architecture & System Design`
   - `Milestones & Tasks`
   - `Decisions (ADR)`
   - `Research & References`

   Other nodes hang off the branch they belong to.
5. **Links go both ways**, by ID only: `[[id:<uuid>][Node Title]]`. When a parent
   links to a child, the child links back. Never link by file path.
6. **The notes are a standalone knowledge vault of one project.** A reader with only
   the vault must understand every node. Links between nodes of the same vault
   (rule 5) are internal; everything else is external: repo files, local documents,
   tickets, commits, web pages, and other vaults or spaces.
   - **Avoid external references.** Write the facts, figures, rules and reasoning into
     the node. Never write "see X", "details in X" or "mirrored in X" instead of the
     content.
   - **If a reference cannot be avoided, link it with a permalink**, one that keeps
     pointing at the same thing. The node must still make sense without opening it.

     | Target | Permalink |
     |---|---|
     | Repo file or lines | `https://github.com/<org>/<repo>/blob/<40-char-sha>/<path>#L10-L20` |
     | Commit | `https://github.com/<org>/<repo>/commit/<40-char-sha>` |
     | Issue or PR | `https://github.com/<org>/<repo>/issues/<n>` or `/pull/<n>` |
     | Web page | The publisher's permanent or versioned URL (DOI, dated or versioned page), or an existing web archive snapshot |

   - Not permalinks: branch URLs (`blob/dev/...`), `latest` URLs, local or `file:`
     paths, and bare file names, ticket numbers or SHAs without a link.
   - Before using a repo permalink, check that the commit is pushed
     (`git branch -r --contains <sha>` prints a branch) and holds the file
     (`git cat-file -e <sha>:<path>`).
   - **No permalink available** (untracked or local file, unpushed commit, page with
     no stable URL): do not reference it. Put the needed content in the node, with the
     date and who stated it. Do not publish, push or submit anything to an archive
     service just to get a permalink.
7. **Sync after writing**, then check the result:

   ```sh
   python3 <skill-dir>/scripts/roam.py sync <space>
   ```

   It binds the space's notes and database together, reloads unmodified Emacs buffers
   that are stale, and refreshes an open `org-roam-ui` tab. The graph shows the space
   chosen with `M-x my/org-roam-switch`.

   If Emacs is not running, tell the user. Do not write to the database yourself.

## Using the MCP tools

| Task | How |
|---|---|
| Find | `search_nodes`, `get_node`, `get_backlinks` |
| Create | `create_node` with `title`; it returns the ID. Then rewrite the header (rule 3) |
| Edit | Edit the `.org` file directly (`get_node` gives its path) |
| Link | Write the link into the file, or `add_link` (appends a bare link at the end) |

- **Do not use `update_node`.** It replaces the whole file, including the ID.
- A new node is invisible to search, `get_node` and `add_link` until you sync.
- `create_node` writes only `:ID:` in the drawer, so the header is incomplete
  until you replace it. Keep the ID it generated.
- Your agent may prefix these tool names with the server name. If the tools are not
  loaded, check that the space's `mcp_server` is registered, then restart the agent.

## Order of work

1. Search for existing nodes.
2. Create all missing nodes and keep the returned IDs.
3. In each file, write the full header and add the links in both directions.
4. Sync.
5. Verify: `get_backlinks` on each new node returns the expected sources, and
   each file you created or populated has the marks from rule 3.
6. Check rule 6 on each file you created or edited. This lists likely violations
   (exit code 1 if any):

   ```sh
   python3 <skill-dir>/scripts/roam.py check <files>
   ```

   Then read the files for what a pattern misses (ticket numbers, SHAs, document
   titles, web URLs). Fix violations in text you wrote; report older ones to the user.
7. Report the nodes created or changed. The graph is at
   `http://127.0.0.1:35901` once `org-roam-ui-mode` is on.
