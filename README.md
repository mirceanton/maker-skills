# maker-skills

Hermes `maker` profile: designs functional FDM parts with SolidCraft and versions them in
ModelHub. Start with [AGENTS.md](AGENTS.md) (workflow, printer, repo rules). Skills live in
[`skills/`](skills), references in [`docs/`](docs).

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
