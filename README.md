# maker-skills

Skills and reference docs for designing functional FDM parts with SolidCraft and versioning
them in ModelHub. Used by the Hermes `maker` profile and any harness that reads `SKILL.md`.
Start with [AGENTS.md](AGENTS.md) (workflow, printer, repo rules). Skills live in
[`.agents/skills/`](.agents/skills), references in [`docs/`](docs).

## Using another harness

Start the tool in the repo root. Codex and OpenCode read `.agents/skills/`; Claude Code reads it
through the `.claude/skills` symlink and gets `AGENTS.md` through `CLAUDE.md`. Add the MCP servers
listed below in that tool's own config. On macOS the scripts use SolidCraft.app.

## Hermes setup

The profile itself (`config.yaml`, `SOUL.md`) is configured by hand and not tracked here. You can
ask Hermes to follow these steps; run them inside the pod, in the `maker` profile.

### Done by a person first

These live outside the profile, so the agent cannot grant them to itself:

- In home-ops (`apps/ai/hermes`), the `hermes-agentgateway` identity holds the model roles you
  use and `mcp.modelhub`, `mcp.github`, `mcp.exa`, `mcp.tavily`.
- A `maker` profile exists with a model provider that works.

### Steps

1. Clone and install the tools:

   ```sh
   git clone https://github.com/mirceanton/maker-skills /opt/data/profiles/maker/workspace/maker-skills
   HERMES_HOME=/opt/data/profiles/maker /opt/data/profiles/maker/workspace/maker-skills/scripts/setup.sh
   ```

   `setup.sh` installs `solidcraft-cli` with mise and sets `SOLIDCRAFT_CLI` in the profile `.env`.
   The scripts also need `python3`.

2. Merge into the profile's `config.yaml`, keeping what is already there:

   ```yaml
   terminal:
     cwd: /opt/data/profiles/maker/workspace/maker-skills
     timeout: 300

   skills:
     external_dirs:
       - workspace/maker-skills/.agents/skills
     create_dir: workspace/maker-skills/.agents/skills

   mcp_servers:
     ModelHub:
       url: http://agentgateway.ai-system.svc.cluster.local:3000/mcp/modelhub
       headers:
         Authorization: Bearer ${AGENTGATEWAY_API_KEY}
     GitHub:
       url: http://agentgateway.ai-system.svc.cluster.local:3000/mcp/github
       headers:
         Authorization: Bearer ${AGENTGATEWAY_API_KEY}
     Exa:
       url: http://agentgateway.ai-system.svc.cluster.local:3000/mcp/exa
       headers:
         Authorization: Bearer ${AGENTGATEWAY_API_KEY}
     Tavily:
       url: http://agentgateway.ai-system.svc.cluster.local:3000/mcp/tavily
       headers:
         Authorization: Bearer ${AGENTGATEWAY_API_KEY}

   secrets:
     command:
       enabled: true
       command: printf 'AGENTGATEWAY_API_KEY=%s\n' "$(cat /etc/hermes-secrets/agentgateway/key)"
   ```

3. Restart the `maker` gateway, then check that the six skills are listed and the four MCP servers
   connect.

Update later with `git pull` in the clone.
