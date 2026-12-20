---
name: maker-setup
description: "Use to set up or check this workspace's tools: SolidCraft, ModelHub, GitHub, web search."
version: 1.0.0
author: maker
license: MIT
metadata:
  hermes:
    tags: [setup, onboarding]
---

# Maker workspace setup

Check what this workspace needs, fix what you can, and report the rest. Safe to run again.

## Rules

- Check first. Change nothing until you have shown what is missing.
- Before installing a tool or editing any harness or profile config, show the exact change and get
  an explicit yes. Keep existing settings: add to them, never replace the file.
- Never ask for tokens or passwords in chat, and never write them into this repo. Tell the user
  where to put them.
- A requirement passes only if the check ran and succeeded. Configured is not the same as working.

## Checks

| Requirement | Passes when |
|---|---|
| `git`, `python3` | both print a version |
| SolidCraft CLI | `"$SOLIDCRAFT_CLI" --version`, or `solidcraft-cli --version`, or the macOS app's CLI runs |
| ModelHub | a read-only call (list or search models) returns through its MCP server |
| GitHub | you can read `mirceanton/maker-skills`, and can push or open a PR (check permissions; push nothing) |
| Web search | a test query returns results, from a built-in tool or an MCP server |
| Skills | every directory in `.agents/skills/` shows up in your available skills |

## Steps

1. Work out which harness you are, then read [references/harnesses.md](references/harnesses.md)
   for where its config lives.
2. Run every check and show the results as a table.
3. For each failure, propose the fix and apply it once approved. If you need a URL (for example the
   ModelHub server), ask the user for it.
4. Run the failed checks again. Some config changes need a restart of the harness: say so instead
   of reporting them as working.
5. End with what passed, what changed, and what the user still has to do.
