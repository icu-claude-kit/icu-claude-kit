---
taskId: kit-aggiornamento
title_it: Kit, controllo aggiornamenti
title_fr: Kit, vérification des mises à jour
description: Weekly kit update check, health check and CLAUDE.md block refresh
cronExpression: "0 9 * * 1"
---

Weekly maintenance of the ICU Claude kit. Write everything to the user in {{LANG}} (it = Italian, fr = French).

1. Run `claude plugin marketplace update icu-claude-kit`, then `claude plugin list` and note the installed version of kit-core.
2. Find doctor.py: `ls ~/.claude/plugins/cache/*/kit-core/*/scripts/doctor.py`, use the newest version folder. Call it DOCTOR.
3. Run `python3 DOCTOR status`. List any step that is not ok.
4. Run `python3 DOCTOR block --check`. If it exits 1, show the output of `python3 DOCTOR block --dry-run` and tell the user to type /kit aggiorna (it) or /kit mettre à jour (fr) to apply it. Do not apply it yourself.
5. Report in at most 8 lines: version, what changed (from docs/{{LANG}}/changelog.md in the marketplace checkout under ~/.claude/plugins/marketplaces/icu-claude-kit/), missing steps, pending CLAUDE.md block update. If everything is fine, one line.

Do not install, delete or send anything.
