# cyclops-skills

Cyclops skills for Hermes Agent, shared by [@nandooliauw](https://github.com/nandooliauw).

## Install

Option A — add this repo as a skill source (tap):

```bash
hermes skills tap add nandooliauw/cyclops-skills
hermes skills install nandooliauw/cyclops-skills/cyclops-upload-check
```

Option B — install straight from the raw file:

```bash
hermes skills install https://raw.githubusercontent.com/nandooliauw/cyclops-skills/main/skills/cyclops-upload-check/SKILL.md
```

Option C — manual: copy `skills/<name>/SKILL.md` into `~/.hermes/skills/<name>/`.

## Skills

| Skill | What it does | Needs |
| --- | --- | --- |
| [`cyclops-upload-check`](skills/cyclops-upload-check/SKILL.md) | Check Cyclops `Error` jobs: verify in a browser whether the post actually went up on the account profile, then fill the post URL. Read-only by default; stops the batch on captcha / login wall. | Cyclops MCP servers (`cyclops-be-mcp`, `cyclops-mongo-mcp`) and a browser tool. Those servers are private infrastructure — the skill documents the procedure, it does not ship them. |

## Notes

- Skills are plain `SKILL.md` files (YAML frontmatter + markdown). Read one before installing it.
- These are personal workflows written for one specific environment; adapt names/IDs to yours.
