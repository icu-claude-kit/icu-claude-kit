# Collaudo

Runs the real `doctor.py` in a fake HOME (temporary folder, deleted at the end). The real `~/.claude`, vault and Drive are never touched; the fake Drive account is `test@example.com`, the fake Applications folder comes from `KIT_APPS_DIR`.

```bash
bash collaudo/check.sh
```

Must print `check ok`. Covers: empty state, French init, CLAUDE.md block (written, idempotent, personal notes kept, backup), vault skeleton without overwriting, Drive detection with a localized root (Mon Drive), manual and Claude steps, the release gate on a clean repo and on a dirty copy (forbidden files, personal paths, denylist tokens, docs parity), `claude plugin validate`.

Before every release: this check and `python3 release/check_release.py` both green. Every bug found in a pilot install becomes one more assert in `check.sh` before the fix.
