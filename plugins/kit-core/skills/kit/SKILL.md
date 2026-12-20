---
name: kit
description: Install, check, update, uninstall and explain the ICU Claude kit (Claude Code + Obsidian vault + Google Drive + wiki + scheduled tasks). Use when the user types /kit, asks to install or set up the kit, asks where the installation stands, asks to update the kit, or asks how the system works or where to save things. Trigger phrases: installa il kit, stato del kit, aggiorna il kit, disinstalla il kit, come funziona, dove salvo; installe le kit, état du kit, mets à jour le kit, désinstalle le kit, comment ça marche, où enregistrer.
---

# /kit

Instructions for Claude. Speak to the user in their kit language (`lang` in `~/.claude/kit/state.json`; before it exists, ask: italiano o français?). Never paste these English instructions to the user.

`DOCTOR` = `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/doctor.py"`. If the variable is empty in your shell, locate the plugin with `ls ~/.claude/plugins/cache/*/kit-core/*/scripts/doctor.py` and use the newest. Run each DOCTOR command as its own Bash call, with the full path written out: no shell variables, no `&&` or `;` chains. Compound commands trigger extra permission prompts for the user.

## Modes

Pick from the user's words; default is **install/continue**.

### Install / continue
1. Run `DOCTOR status --json`. It is the only source of truth: never assume a step is done.
2. Walk the first step with `ok: false` (optional steps last, and only if the user wants them). Show the step title, say in one or two sentences what it does and why.
3. By kind:
   - `auto`: show the `fix` command, ask for a yes, run it, then re-run status.
   - `manual`: give the user the `help` text as short numbered actions, wait for "fatto / fait", re-run status. If still failing, diagnose from the check command; do not mark it done.
   - `claude`: do it yourself in this session (see below), then `DOCTOR mark <id>` only after you verified it.
4. Repeat until status prints `check ok`. The user may stop anytime: the state file and the SessionStart reminder resume from the same step next session.

Step specifics:
- `lingua`: ask language and vault path (default `~/Obsidian Vault`), then `DOCTOR init --lang .. --vault ..`.
- `homebrew`: the official installer asks for the Mac password, so the user runs it in the Terminal app, never you. Remind them to run the "Next steps" lines the installer prints, otherwise `brew` is missing from the PATH. Without an admin account they need their IT department: stop there and say so.
- `regole`: run `DOCTOR block --dry-run`, show the diff, ask, then `DOCTOR block`. The block between the KIT markers is managed; everything outside it belongs to the user and is never touched.
- `drive`: if `DOCTOR drive` returns several roots, ask which account and pass `--path`.
- `connettori`: the user enables connectors in Claude settings. Verify by checking that PubMed tools are available to you (ToolSearch "pubmed"). Missing ones are not blocking: say which skills will not work without them.
- `attivita`: for each file in `${CLAUDE_PLUGIN_ROOT}/templates/scheduled/`, read its frontmatter (`taskId`, `title_<lang>`, `description`, `cronExpression`) and body; in the body replace `{{VAULT}}`, `{{LANG}}`, `{{TOPICS}}` (ask the user for 3 to 6 clinical topics for the literature report). Show the list with days and times, ask once, then create each with the scheduled-tasks tool (`create_scheduled_task`: taskId, title, description, cronExpression, prompt = the filled body). Tell the user that scheduled tasks run only while the Mac is awake and the Claude app is open.
- `prova`: create `Task/_tasks/Prova kit.md` with the task frontmatter from `_VAULT.md`, ask the user to open it in Obsidian, then mark.

Safety: never type passwords, OAuth codes or API keys for the user; they sign in themselves. Ask before every install command. Never write patient data anywhere.

### Status
Run `DOCTOR status` and summarise: done, missing, next step.

### Update
1. Plugins update themselves if auto-update is on (`/plugin`, Marketplaces). If the user asks to update now: `claude plugin marketplace update icu-claude-kit` then `claude plugin update kit-core@icu-claude-kit`, and tell them to restart the session.
2. `DOCTOR block --check`; if it exits 1, show `DOCTOR block --dry-run` and ask before `DOCTOR block`.
3. Show the new entries of `docs/<lang>/changelog.md` from the plugin's marketplace checkout.
4. Re-run status.

### Uninstall
Show the list below and ask once before acting. The vault, the Drive folders and everything outside the KIT markers belong to the user: never delete them.
1. Scheduled tasks: list them with the scheduled-tasks tool and delete the kit ones (taskId `kit-aggiornamento`, `manutenzione-vault`, `report-letteratura`). Without the tool (terminal session), tell the user to delete them from the app sidebar.
2. `DOCTOR block --remove` (a backup goes to `CLAUDE.md.bak-kit`).
3. Delete the `kit/` folder in the Claude config dir (`~/.claude/kit/`, or `$CLAUDE_CONFIG_DIR/kit/`): it holds only the kit state.
4. Ask whether to keep the third-party plugins, which work on their own. To remove them: `claude plugin uninstall <p>@medsci-skills` for medsci-literature, medsci-data, medsci-analysis, medsci-writing, medsci-review, medsci-presentation, medsci-submission; `claude plugin uninstall claude-obsidian@agricidaniel-claude-obsidian`; `claude plugin uninstall knowledge_management@ai-modules`; then `claude plugin marketplace remove` for `medsci-skills`, `agricidaniel-claude-obsidian`, `ai-modules`.
5. Last, because it removes this skill: `claude plugin uninstall kit-ricerca@icu-claude-kit`, `claude plugin uninstall kit-core@icu-claude-kit` and `claude plugin marketplace remove icu-claude-kit`. Tell the user to restart the session.

### Help / how it works
Answer from `docs/<lang>/` in the kit repository (quickstart, guide). Short answers, with the exact folder or command. The saving rules are in the KIT block of `~/.claude/CLAUDE.md`.
