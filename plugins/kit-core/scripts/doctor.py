#!/usr/bin/env python3
"""Kit doctor: single source of truth for the installation state.

Subcommands:
  status [--json]                 run every step check, print the report
  init --lang it|fr --vault PATH  write language and vault path to the state file
  block [--check|--dry-run|--remove]  write/refresh (or remove) the KIT block in ~/.claude/CLAUDE.md
  vault                           copy the vault skeleton (never overwrites)
  drive [--path DIR]              detect the Google Drive root, create kit folders
  mark STEP_ID                    record a step that Claude completed in-session
  session-start                   SessionStart hook: remind if onboarding is incomplete

Stdlib only. State lives in <claude dir>/kit/state.json, where <claude dir> is CLAUDE_CONFIG_DIR
or ~/.claude (both read at run time, so tests can point them at a fake home).
"""
import argparse
import difflib
import glob
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
START, END = "<!-- KIT:START", "<!-- KIT:END -->"
DRIVE_ROOT_NAMES = ("My Drive", "Il mio Drive", "Mon Drive")
DRIVE_FOLDERS = ("Medicina", "Backup Claude Config")


def home():
    return Path(os.environ["HOME"])


def claude_dir():
    """Claude Code user config dir: KIT_CLAUDE_DIR (tests only), CLAUDE_CONFIG_DIR, else ~/.claude."""
    return Path(os.environ.get("KIT_CLAUDE_DIR") or os.environ.get("CLAUDE_CONFIG_DIR") or home() / ".claude")


def state_path():
    return claude_dir() / "kit" / "state.json"


def load_state():
    p = state_path()
    return json.loads(p.read_text()) if p.exists() else {}


def save_state(s):
    p = state_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(s, indent=2, ensure_ascii=False) + "\n")


def version():
    return json.loads((KIT / ".claude-plugin" / "plugin.json").read_text())["version"]


def steps():
    return json.loads((KIT / "steps.json").read_text())["steps"]


def fill(cmd, s):
    return cmd.format(
        home=home(), claude_dir=claude_dir(), kit=KIT, vault=s.get("vault", ""), drive=s.get("drive", ""),
        lang=s.get("lang", ""), apps=os.environ.get("KIT_APPS_DIR", "/Applications"),
    )


def step_ok(step, s):
    if step["id"] in s.get("done", []):
        return True
    if "check" not in step:
        return False
    r = subprocess.run(fill(step["check"], s), shell=True, capture_output=True, timeout=20)
    return r.returncode == 0


def report(s):
    return [dict(id=st["id"], kind=st["kind"], optional=st.get("optional", False),
                 ok=step_ok(st, s), title=st.get("title_" + (s.get("lang") or "it")),
                 help=st.get("help_" + (s.get("lang") or "it")), fix=fill(st["fix"], s) if "fix" in st else None)
            for st in steps()]


def cmd_status(a):
    s = load_state()
    rows = report(s)
    if a.json:
        print(json.dumps({"version": version(), "state": s, "steps": rows}, indent=2, ensure_ascii=False))
        return 0
    for i, r in enumerate(rows, 1):
        mark = "ok " if r["ok"] else ("-- " if r["optional"] else "XX ")
        print(f"{mark} {i:2}. {r['title']}")
    missing = [r for r in rows if not r["ok"] and not r["optional"]]
    print("check ok" if not missing else f"{len(missing)} mancanti / manquants")
    return 0 if not missing else 1


def cmd_init(a):
    s = load_state()
    s.update(lang=a.lang, vault=str(Path(a.vault).expanduser().resolve()))
    save_state(s)
    print(f"lang={s['lang']} vault={s['vault']}")
    return 0


def render_block(lang):
    body = (KIT / "templates" / "claude-md" / f"kit.{lang}.md").read_text().strip()
    return f"{START} v{version()} -->\n{body}\n{END}"


def merged_claude_md(lang):
    p = claude_dir() / "CLAUDE.md"
    old = p.read_text() if p.exists() else ""
    block = render_block(lang)
    if START in old and END in old:
        pre, rest = old.split(START, 1)
        post = rest.split(END, 1)[1]
        new = pre + block + post
    else:
        new = block + "\n\n" + old if old else block + "\n"
    return p, old, new


def cmd_unblock():
    p = claude_dir() / "CLAUDE.md"
    old = p.read_text() if p.exists() else ""
    if START not in old or END not in old:
        print("nessun blocco KIT / aucun bloc KIT")
        return 0
    pre, rest = old.split(START, 1)
    post = rest.split(END, 1)[1]
    new = pre.rstrip("\n") + "\n\n" + post.lstrip("\n") if pre.strip() else post.lstrip("\n")
    shutil.copy2(p, p.with_name("CLAUDE.md.bak-kit"))
    p.write_text(new)
    print(f"blocco KIT tolto da / bloc KIT retiré de {p}")
    return 0


def cmd_block(a):
    if a.remove:
        return cmd_unblock()
    s = load_state()
    if not s.get("lang"):
        print("lingua non impostata / langue non définie: doctor.py init", file=sys.stderr)
        return 2
    p, old, new = merged_claude_md(s["lang"])
    if a.check:
        return 0 if old == new else 1
    if a.dry_run:
        sys.stdout.writelines(difflib.unified_diff(old.splitlines(True), new.splitlines(True), "CLAUDE.md", "CLAUDE.md (kit)"))
        return 0
    p.parent.mkdir(parents=True, exist_ok=True)
    if p.exists() and old != new:
        shutil.copy2(p, p.with_name("CLAUDE.md.bak-kit"))
    p.write_text(new)
    print(f"blocco KIT v{version()} scritto in {p}")
    return 0


def copy_tree(src, dst, copied, skipped):
    for f in sorted(src.rglob("*")):
        if f.is_dir() or f.name == ".DS_Store":
            continue
        target = dst / f.relative_to(src)
        if target.exists():
            skipped.append(str(target))
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(f, target)
        copied.append(str(target))


def cmd_vault(a):
    s = load_state()
    if not s.get("vault") or not s.get("lang"):
        print("doctor.py init prima / d'abord", file=sys.stderr)
        return 2
    vault, tpl = Path(s["vault"]), KIT / "templates" / "vault"
    copied, skipped = [], []
    copy_tree(tpl / s["lang"], vault, copied, skipped)  # language overlay first: wins over common
    copy_tree(tpl / "common", vault, copied, skipped)
    print(f"copiati/copiés {len(copied)}, già presenti/déjà présents {len(skipped)}")
    for f in skipped:
        print("  skip", f)
    return 0


def find_drive_roots():
    roots = []
    for acc in glob.glob(str(home() / "Library" / "CloudStorage" / "GoogleDrive-*")):
        roots += [str(Path(acc) / n) for n in DRIVE_ROOT_NAMES if (Path(acc) / n).is_dir()]
    return roots


def cmd_drive(a):
    s = load_state()
    if a.path:
        root = str(Path(a.path).expanduser())
    else:
        roots = find_drive_roots()
        if len(roots) != 1:
            print(json.dumps({"drive_roots": roots}, ensure_ascii=False))
            print("0 o più account: scegli con --path / 0 ou plusieurs comptes : choisis avec --path", file=sys.stderr)
            return 2
        root = roots[0]
    for name in DRIVE_FOLDERS:
        (Path(root) / name).mkdir(exist_ok=True)
    s["drive"] = root
    save_state(s)
    print(f"drive={root}")
    return 0


def cmd_mark(a):
    if a.step not in {st["id"] for st in steps()}:
        print(f"passo sconosciuto / étape inconnue: {a.step}", file=sys.stderr)
        return 2
    s = load_state()
    s["done"] = sorted(set(s.get("done", [])) | {a.step})
    save_state(s)
    return 0


def cmd_session_start(a):
    s = load_state()
    if not s.get("lang"):
        print("[kit] Kit installato ma non configurato: scrivi /kit per iniziare. "
              "Kit installé mais pas configuré : tape /kit pour commencer.")
        return 0
    rows = [r for r in report(s) if not r["optional"]]
    todo = [i for i, r in enumerate(rows, 1) if not r["ok"]]
    if not todo:
        return 0
    i = todo[0]
    msg = {"it": "[kit] Installazione al passo {i} di {n}: {t}. Scrivi /kit per continuare.",
           "fr": "[kit] Installation à l'étape {i} sur {n} : {t}. Tape /kit pour continuer."}[s["lang"]]
    print(msg.format(i=i, n=len(rows), t=rows[i - 1]["title"]))
    return 0


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("status"); p.add_argument("--json", action="store_true"); p.set_defaults(f=cmd_status)
    p = sub.add_parser("init"); p.add_argument("--lang", choices=["it", "fr"], required=True)
    p.add_argument("--vault", required=True); p.set_defaults(f=cmd_init)
    p = sub.add_parser("block"); g = p.add_mutually_exclusive_group()
    g.add_argument("--check", action="store_true"); g.add_argument("--dry-run", action="store_true")
    g.add_argument("--remove", action="store_true"); p.set_defaults(f=cmd_block)
    sub.add_parser("vault").set_defaults(f=cmd_vault)
    p = sub.add_parser("drive"); p.add_argument("--path"); p.set_defaults(f=cmd_drive)
    p = sub.add_parser("mark"); p.add_argument("step"); p.set_defaults(f=cmd_mark)
    sub.add_parser("session-start").set_defaults(f=cmd_session_start)
    a = ap.parse_args()
    sys.exit(a.f(a))


if __name__ == "__main__":
    main()
