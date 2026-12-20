# icu-claude-kit

Claude Code + Obsidian + Google Drive kit for ICU clinicians and researchers. macOS only.

- Italiano: [docs/it/quickstart.md](docs/it/quickstart.md)
- Français : [docs/fr/quickstart.md](docs/fr/quickstart.md)
- Guida / Guide: [docs/it/guide.md](docs/it/guide.md) · [docs/fr/guide.md](docs/fr/guide.md)

Community project, not affiliated with Anthropic.

Study material, not clinical guidelines. Never enter identifiable patient data.
Materiale di studio, non linee guida. / Matériel d'étude, pas des recommandations cliniques.

## Layout

- `.claude-plugin/marketplace.json`: plugin marketplace
- `plugins/kit-core/`: `/kit` skill, `scripts/doctor.py`, `steps.json`, templates (CLAUDE.md block, vault, scheduled tasks)
- `docs/it`, `docs/fr`: user docs, same files in both languages
- `release/check_release.py`: release gate (must print `release ok`)
- `collaudo/check.sh`: install test in a fake HOME (must print `check ok`)

## Plugins in this marketplace

- `kit-core`: guided onboarding (/kit), health check, shared rules, vault template, scheduled tasks
- `kit-ricerca`: research skills (scrivi-paper, journal-club, excalidraw-schema, strip-watermarks)

## Third-party plugins

The onboarding installs these MIT-licensed projects from their own marketplaces, unmodified:

- [Aperivue/medsci-skills](https://github.com/Aperivue/medsci-skills): literature, data, analysis, writing, review, presentation, submission
- [AgriciDaniel/claude-obsidian](https://github.com/AgriciDaniel/claude-obsidian): wiki workflows in the Obsidian vault
- [theafh/ai-modules](https://github.com/theafh/ai-modules) (`knowledge_management`): wiki maintenance

## Maintainer tools

- `release/export_wiki.py`: exports a cleaned copy of a wiki for sharing outside the kit (filter, cleanup, disclaimer)
