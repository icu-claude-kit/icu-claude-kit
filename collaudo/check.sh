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
VER=$(python3 -c "import json;print(json.load(open('$KIT/.claude-plugin/plugin.json'))['version'])")
want "blocco scritto con la versione del plugin" "grep -q \"KIT:START v$VER\" $HOME/.claude/CLAUDE.md"
want "blocco in francese" "grep -q 'Réponds toujours en français' $HOME/.claude/CLAUDE.md"
want "note personali conservate" "grep -q 'riga personale' $HOME/.claude/CLAUDE.md"
want "backup creato" "test -f $HOME/.claude/CLAUDE.md.bak-kit"
$D block >/dev/null
want "idempotente: un solo blocco" "test \$(grep -c 'KIT:START' $HOME/.claude/CLAUDE.md) -eq 1"
want "block --check ora ok" "$D block --check"

C2="$T/altro-config"; mkdir -p "$C2/kit"; cp "$HOME/.claude/kit/state.json" "$C2/kit/"
CLAUDE_CONFIG_DIR="$C2" $D block >/dev/null
want "CLAUDE_CONFIG_DIR: blocco scritto nella config indicata" "grep -q KIT:START $C2/CLAUDE.md"
want "CLAUDE_CONFIG_DIR: ~/.claude/CLAUDE.md non toccato" "test \$(grep -c KIT:START $HOME/.claude/CLAUDE.md) -eq 1"

printf 'regola mia\n' > "$C2/CLAUDE.md"; CLAUDE_CONFIG_DIR="$C2" $D block >/dev/null
CLAUDE_CONFIG_DIR="$C2" $D block --remove >/dev/null
want "block --remove: blocco tolto" "! grep -q KIT: $C2/CLAUDE.md"
want "block --remove: testo personale intatto" "test \"\$(cat $C2/CLAUDE.md)\" = 'regola mia'"
want "block --remove: idempotente" "CLAUDE_CONFIG_DIR=$C2 $D block --remove"

echo "3. vault"
mkdir -p "$T/Vault/Task/_tasks"; echo "mio" > "$T/Vault/Dashboard.md"
$D vault >/dev/null
want "vault ok" "step_ok vault"
want "file utente non sovrascritto" "grep -qx mio $T/Vault/Dashboard.md"
want "overlay francese" "test -f '$T/Vault/Task/_tasks/Exemple de tâche.md'"
want "Dashboard.base francese" "grep -q Échéances $T/Vault/Dashboard.base"
want "wiki pronta, senza cartella condivisa" "test -f $T/Vault/wiki/SCHEMA.md -a ! -e $T/Vault/wiki/condivisa"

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
if [ "${KIT_TEST_NETWORK:-0}" = 1 ]; then
  # real install of the third-party marketplaces (slow, needs network): KIT_TEST_NETWORK=1 bash collaudo/check.sh
  want "plugin terzi mancanti prima" "! step_ok plugin_terzi"
  eval "$($D status --json | python3 -c "import json,sys;print(next(s['fix'] for s in json.load(sys.stdin)['steps'] if s['id']=='plugin_terzi'))")" >/dev/null 2>&1
  want "plugin terzi installati dal fix" "step_ok plugin_terzi"
  for p in medsci-literature medsci-data medsci-analysis medsci-writing medsci-review medsci-presentation medsci-submission; do claude plugin uninstall $p@medsci-skills >/dev/null 2>&1; done
  claude plugin uninstall claude-obsidian@agricidaniel-claude-obsidian >/dev/null 2>&1; claude plugin uninstall knowledge_management@ai-modules >/dev/null 2>&1
  for m in medsci-skills agricidaniel-claude-obsidian ai-modules; do claude plugin marketplace remove $m >/dev/null 2>&1; done
  want "disinstallazione plugin terzi (comandi della skill)" "! step_ok plugin_terzi && ! claude plugin marketplace list 2>&1 | grep -q medsci-skills"
  $D mark plugin_terzi
  claude plugin marketplace add "$REPO" >/dev/null 2>&1
  want "kit-ricerca mancante prima" "! step_ok ricerca"
  eval "$($D status --json | python3 -c "import json,sys;print(next(s['fix'] for s in json.load(sys.stdin)['steps'] if s['id']=='ricerca'))")" >/dev/null 2>&1
  want "kit-ricerca installato dal marketplace locale" "step_ok ricerca"
  claude plugin uninstall kit-ricerca@icu-claude-kit >/dev/null 2>&1; claude plugin marketplace remove icu-claude-kit >/dev/null 2>&1
  want "kit-ricerca disinstallato" "! step_ok ricerca"
else
  $D mark plugin_terzi
fi
for s in strumenti ricerca connettori prova; do $D mark $s; done
want "status: check ok" "$D status | grep -q 'check ok'"
want "session-start muto a installazione completa" "test -z \"\$($D session-start)\""

want "passo homebrew prima di strumenti" "python3 -c \"import json;i=[s['id'] for s in json.load(open('$KIT/steps.json'))['steps']];assert i.index('homebrew')<i.index('strumenti')\""
want "strumenti: fix carica brew shellenv prima di brew install" "python3 -c \"import json;f=next(s['fix'] for s in json.load(open('$KIT/steps.json'))['steps'] if s['id']=='strumenti');assert f.index('shellenv')<f.index('brew install')\""

echo "5b. kit-ricerca"
SP="$REPO/plugins/kit-ricerca/skills/scrivi-paper/scripts"
printf '# T\n\nThis pivotal result \342\200\224 shows it.\n' > "$T/ai.md"; printf '# T\n\nMortality was 30 percent in both groups.\n' > "$T/ok.md"
want "gate anti-AI del plugin: blocca testo con em dash e vocabolario AI" "! python3 $SP/check_ai_patterns.py --manuscript $T/ai.md --strict"
want "gate anti-AI del plugin: trova i suoi probe e passa testo pulito" "python3 $SP/check_ai_patterns.py --manuscript $T/ok.md --strict"
if /usr/bin/python3 -c "import docx" 2>/dev/null; then want "qc_numbers: test k/n" "/usr/bin/python3 $SP/test_qc_numbers_kn.py | grep -q 'check ok'"; fi
find "$REPO/plugins" -name __pycache__ -prune -exec rm -rf {} +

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

echo "7. esportatore wiki"
V="$T/vault-w"; mkdir -p "$V/wiki/concepts" "$V/wiki/raw/articles"
printf -- "---\ntitle: A\nconfidence: high\ntags: [icu]\nsources:\n  - raw/articles/a.md\n---\n# A\nTesto. Vedi [B](b.md) e [T](t.md).\n- Contenuto da validare da Mario.\n" > "$V/wiki/concepts/a.md"
printf -- "---\ntitle: B\nconfidence: high\ntags: [icu]\n---\n# B\nPulita.\n" > "$V/wiki/concepts/b.md"
printf -- "---\ntitle: T\nconfidence: high\ntags: [obsidian]\n---\n# T\n" > "$V/wiki/concepts/t.md"
printf -- "---\ntitle: L\nconfidence: low\ntags: [icu]\n---\n# L\n" > "$V/wiki/concepts/l.md"
printf -- "---\ntitle: P\nconfidence: high\ntags: [icu]\n---\n# P\nCaso di tokenpersonale.\n" > "$V/wiki/concepts/p.md"
printf -- "---\nsource_url: https://doi.org/10.1/x\n---\n# a\n**File:** /Us""ers/x/Drive/a.pdf\nPDF scaricato da Mario, verificato. Contatto: autore@""ospedale.org\n" > "$V/wiki/raw/articles/a.md"
EX="python3 $REPO/release/export_wiki.py $V $T/wout --denylist $T/deny.txt"
want "validated: solo B" "$EX --mode validated | grep -q 'concepts_pubblicati    1'"
$EX --mode banner >/dev/null
O="$T/wout/wiki"
want "banner: A e B pubblicate, tooling/low/token escluse" "test -f $O/concepts/a.md -a -f $O/concepts/b.md -a ! -e $O/concepts/t.md -a ! -e $O/concepts/l.md -a ! -e $O/concepts/p.md"
want "banner sulla pagina non validata" "grep -q 'non ancora validata' $O/concepts/a.md"
want "disclaimer bilingue" "grep -q 'Matériel d.étude' $O/concepts/b.md"
want "nota di manutenzione tolta" "! grep -q Mario $O/concepts/a.md"
want "link a pagina esclusa diventa testo" "grep -q 'e T\\.' $O/concepts/a.md && grep -q '\\[B\\](b.md)' $O/concepts/a.md"
want "raw citato esportato senza File:, nome, email" "test -f $O/raw/articles/a.md && ! grep -q -e 'File:' -e Mario -e '@' $O/raw/articles/a.md"

echo "8. manifest"
if command -v claude >/dev/null; then
  want "claude plugin validate (marketplace)" "claude plugin validate $REPO"
  want "claude plugin validate (kit-core)" "claude plugin validate $KIT"
else echo "  skip claude CLI assente"; fi

[ $fail -eq 0 ] && echo "check ok" || { echo "check FALLITO"; exit 1; }
