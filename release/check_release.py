#!/usr/bin/env python3
"""Release gate. Exit 0 and print "release ok" only if every check passes.

Checks:
  1. no runtime/secret files (browser profiles, cookies, databases, venvs, local settings, memory)
  2. no secrets or personal paths in file contents (tokens, keys, /Users/<name>, e-mail addresses)
  3. no personal tokens (whole words) from a denylist kept OUTSIDE the repo; KIT_ALLOW=a,b tolerates some
     (default ~/.claude/kit-release-denylist.txt, one case-insensitive substring per line)
  4. docs/it and docs/fr have the same files and the same number of headings
  5. every *.json parses; every SKILL.md has name and description in its frontmatter

Usage: check_release.py [repo_root]
"""
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent)
DENYLIST = Path(os.environ.get("KIT_DENYLIST", Path.home() / ".claude" / "kit-release-denylist.txt"))

BAD_NAME = re.compile(r"(^|/)(Cookies|Login Data|Local Storage|browser_profile|browser_state|\.venv|venv|node_modules|"
                      r"settings\.local\.json|\.credentials[^/]*|\.env|memory)(/|$)|\.(db|sqlite|sqlite3|pyc)$", re.I)
BAD_TEXT = {
    "anthropic key": re.compile(r"sk-ant-[A-Za-z0-9_-]{10,}"),
    "github token": re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}"),
    "google api key": re.compile(r"AIza[0-9A-Za-z_-]{30,}"),
    "private key": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    "personal path": re.compile(r"/Users/[A-Za-z0-9._-]+"),
    "email": re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"),
}
EMAIL_OK = re.compile(r"@(example\.(com|org)|anthropic\.com)$")
SKIP_TEXT = {"check_release.py"}  # this file contains the patterns themselves


def files():
    for p in sorted(ROOT.rglob("*")):
        rel = p.relative_to(ROOT).as_posix()
        if rel.startswith(".git/") or rel == ".git":
            continue
        yield p, rel


def main():
    errors = []
    deny = [l.strip().lower() for l in DENYLIST.read_text().splitlines() if l.strip() and not l.startswith("#")] \
        if DENYLIST.exists() else []
    allow = {x.strip().lower() for x in os.environ.get("KIT_ALLOW", "").split(",") if x.strip()}
    deny = [t for t in deny if t not in allow]
    if not deny:
        print(f"attenzione: denylist assente o vuota ({DENYLIST}), controllo 3 saltato")

    for p, rel in files():
        if BAD_NAME.search(rel):
            errors.append(f"[file vietato] {rel}")
        if p.is_dir() or p.name in SKIP_TEXT:
            continue
        try:
            text = p.read_text()
        except (UnicodeDecodeError, OSError):
            continue
        for label, rx in BAD_TEXT.items():
            for m in rx.finditer(text):
                if label == "email" and EMAIL_OK.search(m.group(0)):
                    continue
                errors.append(f"[{label}] {rel}: {m.group(0)[:40]}")
        both = text + "\n" + rel
        errors += [f"[token personale] {rel}: '{t}'" for t in deny if re.search(r"\b" + re.escape(t) + r"\b", both, re.I)]
        if p.suffix == ".json":
            try:
                json.loads(text)
            except json.JSONDecodeError as e:
                errors.append(f"[json] {rel}: {e}")
        if p.name == "SKILL.md":
            head = text.split("---", 2)[1] if text.startswith("---") else ""
            if not re.search(r"^name:", head, re.M) or not re.search(r"^description:", head, re.M):
                errors.append(f"[skill] {rel}: frontmatter senza name/description")

    it, fr = ROOT / "docs" / "it", ROOT / "docs" / "fr"
    names = lambda d: {p.relative_to(d).as_posix() for p in d.rglob("*.md")} if d.exists() else set()
    for n in sorted(names(it) ^ names(fr)):
        errors.append(f"[parità docs] presente in una sola lingua: {n}")
    for n in sorted(names(it) & names(fr)):
        h = lambda d: sum(1 for l in (d / n).read_text().splitlines() if l.startswith("#"))
        if h(it) != h(fr):
            errors.append(f"[parità docs] {n}: titoli it={h(it)} fr={h(fr)}")

    for e in errors:
        print(e)
    print("release ok" if not errors else f"{len(errors)} errori: rilascio bloccato")
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
