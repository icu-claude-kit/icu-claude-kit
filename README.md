# icu-claude-kit

Claude Code + Obsidian + Google Drive kit for ICU clinicians and researchers. macOS only.

- Italiano: [docs/it/quickstart.md](docs/it/quickstart.md)
- Français : [docs/fr/quickstart.md](docs/fr/quickstart.md)

Community project, not affiliated with Anthropic.

Study material, not clinical guidelines. Never enter identifiable patient data.
Materiale di studio, non linee guida. / Matériel d'étude, pas des recommandations cliniques.

## Layout

- `.claude-plugin/marketplace.json`: plugin marketplace
- `plugins/kit-core/`: `/kit` skill, `scripts/doctor.py`, `steps.json`, templates (CLAUDE.md block, vault, scheduled tasks)
- `docs/it`, `docs/fr`: user docs, same files in both languages
- `release/check_release.py`: release gate (must print `release ok`)
- `collaudo/check.sh`: install test in a fake HOME (must print `check ok`)
