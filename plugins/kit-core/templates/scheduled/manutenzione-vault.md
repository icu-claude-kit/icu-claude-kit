---
taskId: manutenzione-vault
title_it: Manutenzione settimanale del vault
title_fr: Maintenance hebdomadaire du coffre
description: Weekly vault hygiene and backup of ~/.claude to Google Drive
cronExpression: "0 20 * * 0"
---

Weekly maintenance of the Obsidian vault at `{{VAULT}}`. Write the report to the user in {{LANG}} (it = Italian, fr = French).

1. Task notes: in `{{VAULT}}/Task/_tasks/`, list notes whose frontmatter is missing `type`, `status` or `status_label`, and notes with a `deadline` in the past and `status` not `completato`.
2. Wiki: list pages in `{{VAULT}}/wiki/` (excluding `condivisa/`) with no frontmatter `title`, and `[[links]]` that point to notes that do not exist.
3. Shared wiki: if any file under `{{VAULT}}/wiki/condivisa/` was modified locally (newer than the kit update), warn: that folder is overwritten by updates.
4. Backup: read the Drive root from `~/.claude/kit/state.json` (`drive`). Create `<drive>/Backup Claude Config/claude-config-<YYYY-MM-DD>.tar.gz` from `~/.claude` including only `CLAUDE.md`, `skills/`, `agents/`, `kit/`, `scheduled-tasks/` and `projects/*/memory/`. Exclude anything named `*.json` with tokens, `settings.local.json`, `.credentials*`, `sessions/`, `cache/`, `plugins/`. Keep only the two newest archives.
5. Report in at most 10 lines. Fix nothing in the notes: only list.
