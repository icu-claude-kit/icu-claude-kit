#!/bin/bash
# Install test in a fake HOME: runs the real doctor.py, never touches the real ~/.claude.
# Must print "check ok". Every bug found in the pilot becomes one more assert here.
set -u
REPO="$(cd "$(dirname "$0")/.." && pwd)"
KIT="$REPO/plugins/kit-core"
T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT
export HOME="$T/home" KIT_APPS_DIR="$T/Applications"
mkdir -p "$HOME/.claude" "$KIT_APPS_DIR"
D="python3 $KIT/scripts/doctor.py"
fail=0
ok()   { echo "  ok   $1"; }
ko()   { echo "  FAIL $1"; fail=1; }
want() { if eval "$2" >/dev/null 2>&1; then ok "$1"; else ko "$1"; fi; }
step_ok() { $D status --json | python3 -c "import json,sys;r={s['id']:s['ok'] for s in json.load(sys.stdin)['steps']};sys.exit(0 if r['$1'] else 1)"; }

echo "1. stato vuoto"
want "session-start bilingue senza stato" "$D session-start | grep -q 'tape /kit'"
want "status fallisce senza stato" "! $D status"

echo "2. init fr + regole"
printf "# mie note\nriga personale\n" > "$HOME/.claude/CLAUDE.md"
$D init --lang fr --vault "$T/Vault" >/dev/null
want "lingua ok" "step_ok lingua"
want "block --check segnala blocco mancante" "! $D block --check"
$D block >/dev/null
want "blocco scritto" "grep -q 'KIT:START v0.1.0' $HOME/.claude/CLAUDE.md"
want "blocco in francese" "grep -q 'Réponds toujours en français' $HOME/.claude/CLAUDE.md"
want "note personali conservate" "grep -q 'riga personale' $HOME/.claude/CLAUDE.md"
want "backup creato" "test -f $HOME/.claude/CLAUDE.md.bak-kit"
$D block >/dev/null
want "idempotente: un solo blocco" "test \$(grep -c 'KIT:START' $HOME/.claude/CLAUDE.md) -eq 1"
want "block --check ora ok" "$D block --check"

echo "3. vault"
mkdir -p "$T/Vault/Task/_tasks"; echo "mio" > "$T/Vault/Dashboard.md"
$D vault >/dev/null
want "vault ok" "step_ok vault"
want "file utente non sovrascritto" "grep -qx mio $T/Vault/Dashboard.md"
want "overlay francese" "test -f '$T/Vault/Task/_tasks/Exemple de tâche.md'"
want "Dashboard.base francese" "grep -q Échéances $T/Vault/Dashboard.base"
want "wiki condivisa presente" "test -f $T/Vault/wiki/condivisa/README.md"

echo "4. drive"
want "drive senza account: exit 2" "! $D drive"
mkdir -p "$HOME/Library/CloudStorage/GoogleDrive-test@example.com/Mon Drive"
$D drive >/dev/null
want "drive rilevato (Mon Drive)" "step_ok drive"
want "cartelle create" "test -d '$HOME/Library/CloudStorage/GoogleDrive-test@example.com/Mon Drive/Backup Claude Config'"

echo "5. passi manuali e di Claude"
want "obsidian mancante" "! step_ok obsidian"
mkdir -p "$KIT_APPS_DIR/Obsidian.app"
want "obsidian rilevato" "step_ok obsidian"
want "mark rifiuta passo inesistente" "! $D mark inesistente"
want "session-start in francese indica il passo" "$D session-start | grep -q 'Installation à l.étape'"
mkdir -p "$HOME/.claude/scheduled-tasks/kit-aggiornamento"
for s in strumenti connettori prova; do $D mark $s; done
want "status: check ok" "$D status | grep -q 'check ok'"
want "session-start muto a installazione completa" "test -z \"\$($D session-start)\""

echo "6. gate di rilascio"
want "repo pulito: release ok" "python3 $REPO/release/check_release.py $REPO"
cp -R "$REPO" "$T/dirty"; rm -rf "$T/dirty/.git"
mkdir -p "$T/dirty/plugins/kit-core/skills/x/data/browser_profile/Default"; touch "$T/dirty/plugins/kit-core/skills/x/data/browser_profile/Default/Cookies"
echo "path /Us""ers/qualcuno/file" > "$T/dirty/leak.md"  # split so this file passes the gate itself
echo "tokenpersonale" > "$T/deny.txt"; echo "contiene tokenpersonale" > "$T/dirty/p.md"
echo "# solo it" > "$T/dirty/docs/it/extra.md"
out="$(KIT_DENYLIST=$T/deny.txt python3 $T/dirty/release/check_release.py $T/dirty)"
for k in "file vietato" "personal path" "token personale" "parità docs"; do
  want "gate blocca: $k" "echo \"\$out\" | grep -q '$k'"
done

echo "7. manifest"
if command -v claude >/dev/null; then
  want "claude plugin validate (marketplace)" "claude plugin validate $REPO"
  want "claude plugin validate (kit-core)" "claude plugin validate $KIT"
else echo "  skip claude CLI assente"; fi

[ $fail -eq 0 ] && echo "check ok" || { echo "check FALLITO"; exit 1; }
