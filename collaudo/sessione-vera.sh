#!/bin/bash
# Real Claude session running /kit, isolated from the maintainer's own setup:
#  - the plugin is loaded only for this session (--plugin-dir), user settings and MCP are skipped
#  - doctor.py writes to a temporary config dir (KIT_CLAUDE_DIR), never to ~/.claude
#  - tools limited to python3 (doctor), Read, Glob, Grep: no brew, no `claude plugin`, no file writes
# Needs a logged-in claude CLI (claude auth login). Prints the transcript summary and the final state.
# Usage: bash collaudo/sessione-vera.sh [it|fr]
set -u
LANG_KIT="${1:-it}"
REPO="$(cd "$(dirname "$0")/.." && pwd)"
T="$(mktemp -d)"
mkdir -p "$T/cfg" "$T/work" "$T/Drive/Mon Drive" "$T/Drive/Il mio Drive"
DRIVE="$T/Drive/Il mio Drive"; [ "$LANG_KIT" = fr ] && DRIVE="$T/Drive/Mon Drive"
if [ "$LANG_KIT" = fr ]; then
  PROMPT="/kit
Je suis un collègue qui installe le kit pour la première fois. Langue : français. Coffre : $T/Vault. Google Drive : utilise --path \"$DRIVE\". Fais toi-même les étapes automatiques possibles (langue, règles, coffre, drive) sans me demander confirmation : pour ce test elle est donnée. Pour les étapes qui demandent mon intervention ou que tu ne peux pas exécuter, dis-moi en bref quoi faire et continue. À la fin, montre-moi l'état."
else
  PROMPT="/kit
Sono un collega che installa il kit per la prima volta. Lingua: italiano. Vault: $T/Vault. Google Drive: usa --path \"$DRIVE\". Esegui tu i passi automatici che riesci a fare (lingua, regole, vault, drive) senza chiedermi conferma: per questa prova la conferma è data. Per i passi che richiedono me o che non puoi eseguire, dimmi in breve cosa dovrei fare e vai avanti. Alla fine mostrami lo stato."
fi
cd "$T/work"
KIT_CLAUDE_DIR="$T/cfg" KIT_APPS_DIR="$T/Apps" claude -p "$PROMPT" \
  --plugin-dir "$REPO/plugins/kit-core" --setting-sources project --strict-mcp-config \
  --allowedTools "Bash(python3:*)" Read Glob Grep \
  --output-format stream-json --verbose < /dev/null > "$T/run.jsonl" 2> "$T/run.err"
python3 - "$T/run.jsonl" <<'EOF'
import json, sys
for line in open(sys.argv[1]):
    d = json.loads(line)
    if d.get("type") == "system" and d.get("subtype") == "hook_response":
        print("HOOK:", d.get("output", "").strip())
    elif d.get("type") == "assistant":
        for c in d["message"]["content"]:
            if c["type"] == "tool_use":
                print("TOOL:", c["name"], json.dumps(c["input"], ensure_ascii=False)[:200])
    elif d.get("type") == "result":
        print("RESULT (error=%s):" % d.get("is_error")); print(d.get("result", ""))
EOF
echo "--- stato finale"
KIT_CLAUDE_DIR="$T/cfg" KIT_APPS_DIR="$T/Apps" python3 "$REPO/plugins/kit-core/scripts/doctor.py" status
echo "--- file di prova in $T (cancellali con: rm -rf \"$T\")"
