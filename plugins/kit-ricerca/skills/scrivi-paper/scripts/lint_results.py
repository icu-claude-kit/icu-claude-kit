#!/usr/bin/env python3
"""
lint_results.py — flag interpretation that leaked into the Results section (WARN, non-blocking).

Results describe only; every interpretation, mechanism, and literature comparison belongs in the
Discussion (see references/section_guides/results.md). This is a light reminder, not a hard gate:
it prints the sentences that carry an interpretive marker so a human can move them, and exits 0.

Conservative marker set (kept deliberately narrow to avoid false positives — "associated with",
"was higher", "did not differ" are fine and never flagged):
  indicat* · suggest* · implies/imply · may/might reflect · consistent with · in agreement with ·
  in line with · because · due to · a closing ", <verb>ing" (suggesting/indicating/reflecting/…).

Usage:
  python3 lint_results.py manuscript.docx
"""

import re
import sys

try:
    import docx
except ImportError:
    print("lint_results: python-docx not installed", file=sys.stderr)
    sys.exit(0)

MARKERS = re.compile(
    r"\b(indicat\w+|suggest\w+|impl(?:ies|y)|may\sreflect|might\sreflect|"
    r"consistent\swith|in\sagreement\swith|in\sline\swith|because|due\sto)\b"
    r"|,\s(?:suggest|indicat|highlight|reflect|impl|support|confirm)\w*ing\b",
    re.IGNORECASE,
)


def results_paragraphs(doc):
    out, on = [], False
    for p in doc.paragraphs:
        t = p.text.strip()
        if not t:
            continue
        if re.fullmatch(r"RESULTS", t, re.IGNORECASE):
            on = True
            continue
        if re.fullmatch(r"DISCUSSION", t, re.IGNORECASE):
            break
        if on:
            out.append(t)
    return out


def main():
    if len(sys.argv) != 2:
        print("usage: lint_results.py manuscript.docx", file=sys.stderr)
        return 0
    doc = docx.Document(sys.argv[1])
    hits = []
    for para in results_paragraphs(doc):
        for sent in re.split(r"(?<=[.])\s+", para):
            m = MARKERS.search(sent)
            if m:
                hits.append((m.group(0).strip(", "), sent.strip()))
    if not hits:
        print("lint_results: Results read as description only — no interpretive markers.")
        return 0
    print(f"lint_results: WARN — {len(hits)} possible interpretation(s) in Results "
          f"(move to Discussion, or confirm they are descriptive):")
    for marker, sent in hits:
        print(f"    · [{marker}] {sent[:140]}")
    return 0  # non-blocking


if __name__ == "__main__":
    sys.exit(main())
