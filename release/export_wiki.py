#!/usr/bin/env python3
"""Export the medical part of a personal Obsidian wiki to a publishable tree.

  export_wiki.py VAULT OUT [--mode validated|banner] [--denylist FILE] [--dry-run]

mode validated: only concept pages with confidence high and no validation marker.
mode banner:    concept pages with confidence high or medium; pages carrying a
                validation marker get a warning callout at the top instead of being dropped.

Always: pages with tooling tags are dropped; maintainer notes ("... da parte di X",
"Contenuto da validare da X") are removed; a bilingual disclaimer is added; links to
pages that are not exported become plain text; raw/articles sheets are exported only
when a published page cites them, without their `File:` line (a local Drive path);
any page still containing a denylist token after cleaning is dropped and reported.
OUT/wiki is rewritten on every run (only that subfolder).
"""
import argparse
import os
import re
import shutil
import sys
from pathlib import Path

TOOLING_TAGS = {"claude", "claude-code", "obsidian", "workflow", "vault", "tooling", "mac"}
MARKER = re.compile(r"da validare|non validata|\[!gap\]|da verificare/arricchire|da arricchire", re.I)
MAINT_LINE = re.compile(r"^.*\b(da parte di|da validare da|su richiesta di|decis[oa] da|decisione di)\s+[A-Z][a-z]+\b.*$\n?", re.M)
BY_NAME = re.compile(r"\s+da\s+[A-Z][a-z]+(?=[,.)])")  # "PDF scaricato da X," -> "PDF scaricato,"
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
FILE_LINE = re.compile(r"^(\*\*File:\*\*|File:) .*\n?", re.M)
MDLINK = re.compile(r"\[([^\]]+)\]\(((?:\.\./)?(?:[a-z]+/)?[^)\s]+\.md)\)")
DISCLAIMER = ("> [!info] Materiale di studio, non linee guida: verifica sempre sulla fonte primaria. "
              "/ Matériel d'étude, pas des recommandations : vérifie toujours la source primaire.\n\n")
BANNER = ("> [!warning] Pagina non ancora validata dall'autore sul testo integrale delle fonti. "
          "/ Page pas encore validée par l'auteur sur le texte intégral des sources.\n\n")


def split_fm(text):
    if text.startswith("---\n"):
        end = text.find("\n---", 4)
        if end > 0:
            return text[:end + 4], text[end + 4:]
    return "", text


def field(fm, name):
    m = re.search(rf"^{name}:\s*(.+)$", fm, re.M)
    return m.group(1).strip() if m else ""


def tags(fm):
    return {t.strip().strip("'\"") for t in field(fm, "tags").strip("[]").split(",") if t.strip()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("vault"); ap.add_argument("out")
    ap.add_argument("--mode", choices=["validated", "banner"], default="validated")
    ap.add_argument("--denylist", default=str(Path.home() / ".claude" / "kit-release-denylist.txt"))
    ap.add_argument("--allow", action="append", default=[t for t in os.environ.get("KIT_ALLOW", "").lower().split(",") if t],
                    help="denylist tokens tolerated in wiki content (published scientific facts); default from KIT_ALLOW")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    src, out = Path(a.vault) / "wiki", Path(a.out) / "wiki"
    deny = [l.strip().lower() for l in Path(a.denylist).read_text().splitlines()
            if l.strip() and not l.startswith("#") and l.strip().lower() not in a.allow] \
        if Path(a.denylist).exists() else []

    def denied(text):
        return [d for d in deny if re.search(r"\b" + re.escape(d) + r"\b", text, re.I)]

    stats = {"concepts_totali": 0, "esclusi_tooling": 0, "esclusi_confidence": 0,
             "esclusi_marcatore": 0, "con_banner": 0, "esclusi_token": 0}
    pages, dropped_tokens = {}, []
    for p in sorted((src / "concepts").glob("*.md")):
        stats["concepts_totali"] += 1
        fm, body = split_fm(p.read_text())
        if tags(fm) & TOOLING_TAGS:
            stats["esclusi_tooling"] += 1; continue
        conf, marked = field(fm, "confidence"), bool(MARKER.search(body))
        if conf not in (("high",) if a.mode == "validated" else ("high", "medium")):
            stats["esclusi_confidence"] += 1; continue
        if marked and a.mode == "validated":
            stats["esclusi_marcatore"] += 1; continue
        body = MAINT_LINE.sub("", body)
        if marked:
            body = BANNER + body.lstrip("\n"); stats["con_banner"] += 1
        text = fm + "\n\n" + DISCLAIMER + body.lstrip("\n")
        hit = denied(text)
        if hit:
            stats["esclusi_token"] += 1; dropped_tokens.append((p.name, hit)); continue
        pages["concepts/" + p.name] = EMAIL.sub("[email]", text)

    raw_needed = set()
    for text in pages.values():
        raw_needed |= set(re.findall(r"raw/articles/[A-Za-z0-9._-]+\.md", text))
    raw_ok = 0
    for rel in sorted(raw_needed):
        f = src / rel
        if not f.exists():
            continue
        text = BY_NAME.sub("", MAINT_LINE.sub("", FILE_LINE.sub("", f.read_text())))
        if denied(text):
            dropped_tokens.append((rel, "raw")); continue
        pages[rel] = EMAIL.sub("[email]", text); raw_ok += 1

    def relink(rel, text):
        here = Path(rel).parent
        def fix(m):
            target = (here / m.group(2)).as_posix()
            target = re.sub(r"[^/]+/\.\./", "", target)
            return m.group(0) if target in pages else m.group(1)
        return MDLINK.sub(fix, text)

    pages = {rel: relink(rel, t) for rel, t in pages.items()}
    stats.update(concepts_pubblicati=sum(1 for r in pages if r.startswith("concepts/")), raw_pubblicati=raw_ok)
    for k, v in stats.items():
        print(f"{k:22} {v}")
    for name, hit in dropped_tokens[:15]:
        print(f"  escluso per token: {name} {hit}")
    if a.dry_run:
        return 0
    if out.exists():
        shutil.rmtree(out)
    for rel, text in pages.items():
        (out / rel).parent.mkdir(parents=True, exist_ok=True)
        (out / rel).write_text(text)
    print(f"scritto in {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
