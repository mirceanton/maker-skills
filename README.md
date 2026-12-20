# maker-skills

Hermes `maker` profile: designs functional FDM parts with SolidCraft and versions them in
ModelHub. Start with [AGENTS.md](AGENTS.md) (workflow, printer, repo rules). Skills live in
[`.agents/skills/`](.agents/skills), references in [`docs/`](docs).

## Using another harness

Skills follow the `SKILL.md` format, so the repo also works outside Hermes: start the tool in the
repo root. Codex and OpenCode read `.agents/skills/`; Claude Code reads it through the
`.claude/skills` symlink and gets `AGENTS.md` through `CLAUDE.md`. MCP servers (ModelHub and the
rest) are configured per tool; `config.yaml` only covers Hermes. On macOS the scripts use
SolidCraft.app.

## Install (inside the Hermes pod)

```sh
hermes profile install github.com/mirceanton/maker-skills --name maker -y
git clone https://github.com/mirceanton/maker-skills /opt/data/profiles/maker/workspace/maker-skills
HERMES_HOME=/opt/data/profiles/maker /opt/data/profiles/maker/workspace/maker-skills/scripts/setup.sh
```

Update the profile files after a merge: `hermes profile update maker` (and `git pull` in the
workspace clone for skills/docs/scripts).

Requires the `hermes-agentgateway` identity to hold `model.gpt-6.2-sol` and the `mcp.modelhub`,
`mcp.github`, `mcp.exa`, `mcp.tavily` roles (home-ops `apps/ai/hermes`).
