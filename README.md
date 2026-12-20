# Maker Workspace

Skills and reference docs for designing functional FDM parts with SolidCraft and versioning them in
[ModelHub](https://github.com/mirceanton/model-hub). They work with any agent harness that reads `SKILL.md`.

Start with [AGENTS.md](AGENTS.md) (workflow, printer, repo rules). Skills live in
[`.agents/skills/`](.agents/skills), references in [`docs/`](docs).

## What an agent needs

- **SolidCraft CLI** (`solidcraft-cli`), installed locally. The scripts look for `$SOLIDCRAFT_CLI`,
  then `PATH`, then the macOS SolidCraft app.
- **ModelHub**: access to an instance through its MCP server, to version and save models.
- **GitHub**: access to this repo, to propose new or improved skills (`git`/`gh` or an MCP server).
- **Web search**: the harness's built-in tool, or an MCP server such as Exa or Tavily.
- **`git` and `python3`**.

How each of these is provided depends on the harness, so configure it there.

## Setup

Clone the repo, start the agent in its root and ask it to run the `maker-setup` skill. It checks the
requirements above, fixes what it can after asking, and tells you what is left.

- **Codex, OpenCode**: read `AGENTS.md` and `.agents/skills/`.
- **Claude Code**: gets `AGENTS.md` through `CLAUDE.md`, and the skills through the
  `.claude/skills` symlink.
- **Hermes**: set the working directory to the clone, and point the skills at it in the profile's
  `config.yaml`:

  ```yaml
  terminal:
    cwd: <clone>
  skills:
    external_dirs:
      - <clone>/.agents/skills
    create_dir: <clone>/.agents/skills # new skills land in the repo
  ```

  On Linux, `scripts/setup.sh` installs the SolidCraft CLI into the profile (requires `mise`).

Update later with `git pull`.
