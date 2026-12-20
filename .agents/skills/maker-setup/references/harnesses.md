# Harness notes

Check the harness's current documentation if a path or setting here does not match what you find.

## Claude Code

- Gets `AGENTS.md` through `CLAUDE.md`, and skills through the `.claude/skills` symlink.
- MCP servers: `claude mcp add`. Web search is built in.

## Codex

- Reads `AGENTS.md` and `.agents/skills/`.
- MCP servers: `codex mcp add`, stored in `~/.codex/config.toml`.

## OpenCode

- Reads `AGENTS.md` and `.agents/skills/`.
- MCP servers: the `mcp` key in `opencode.json`. Built-in web search may not be enabled for every
  model provider: test it, and use an MCP server if it is missing.

## Hermes

- Settings live in the profile's `config.yaml`:

  ```yaml
  terminal:
    cwd: <clone>
  skills:
    external_dirs:
      - <clone>/.agents/skills
    create_dir: <clone>/.agents/skills # new skills land in the repo
  ```

- MCP servers go under `mcp_servers` in the same file.
- On Linux, `scripts/setup.sh` installs the SolidCraft CLI into the profile (requires `mise` and
  `HERMES_HOME`).
