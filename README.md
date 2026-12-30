# cyclops-skills

Cyclops skills for Hermes Agent, shared by [@nandooliauw](https://github.com/nandooliauw).

## Install

**One line — paste this to your Hermes agent:**

> Install this Hermes skill: https://raw.githubusercontent.com/nandooliauw/cyclops-skills/main/skills/cyclops-upload-check/SKILL.md

Or run it yourself:

```bash
hermes skills install https://raw.githubusercontent.com/nandooliauw/cyclops-skills/main/skills/cyclops-upload-check/SKILL.md
```

No GitHub token needed (plain `raw.githubusercontent.com` download; the skill is scanned on install).

### Other ways

- **Identifier** (via the skills.sh index) — needs `GITHUB_TOKEN` in `.env` or `gh auth login`, otherwise unauthenticated calls hit GitHub's 60 requests/hour limit:
  ```bash
  hermes skills install nandooliauw/cyclops-skills/cyclops-upload-check
  ```
- **Add this repo as a skill source, then install by name:**
  ```bash
  hermes skills tap add nandooliauw/cyclops-skills
  hermes skills install nandooliauw/cyclops-skills/cyclops-upload-check
  ```
- **Manual:** copy `skills/<name>/SKILL.md` into `~/.hermes/skills/<name>/`.

> `hermes skills install https://github.com/nandooliauw/cyclops-skills` (plain repo URL) is **not** supported — Hermes wants a SKILL.md URL or an identifier. An agent given the repo URL can open `skills/` and pick the SKILL.md itself.

## Skills

| Skill | What it does | Needs |
| --- | --- | --- |
| [`cyclops-upload-check`](skills/cyclops-upload-check/SKILL.md) | Check Cyclops `Error` jobs: verify in a browser whether the post actually went up on the account profile, then fill the post URL. Read-only by default; stops the batch on captcha / login wall. | Cyclops MCP servers (`cyclops-be-mcp`, `cyclops-mongo-mcp`) and a browser tool. Those servers are private infrastructure — the skill documents the procedure, it does not ship them. |
| [`cyclops-retry-job`](skills/cyclops-retry-job/SKILL.md) | List Cyclops `Error` jobs with their reasons, then retry them **per job** with priority 0–4 (`retry_campaign_job`). Asks for the five missing parameters instead of guessing; verifies by read-back. | Same Cyclops MCP servers (`cyclops-be-mcp`, `cyclops-mongo-mcp`). |

## Notes

- Skills are plain `SKILL.md` files (YAML frontmatter + markdown). Read one before installing it.
- These are personal workflows written for one specific environment; adapt names/IDs to yours.
