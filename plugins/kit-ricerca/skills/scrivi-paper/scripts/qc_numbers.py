#!/usr/bin/env python3
"""
qc_numbers.py — deterministic numeric-consistency gate for scrivi-paper (Phase 8).

Turns "Numbers in text == tables == abstract. Always." from a principle into a check.
Runs on the built DOCX(s) — pass the main manuscript and, when present, the supplementary.

Checks (each a hard FAIL if it does not hold):
  1. Table arithmetic — for a comparison table whose header gives per-column group sizes
     "(n=NNN)" and whose Total column equals the sum of the group columns, every count row
     must satisfy  group1 + group2 (+ …) == Total, and every "count (pct)" cell must satisfy
     pct == round(100*count/column_n, 1); a cell written "k/n (pct)" is checked against its own n
     (row-specific denominators such as deaths/patients with known status).
  2. Prose ↔ denominator — every in-text "N (P.p%)" must have a clean integer denominator
     (P.p == round(100*N/d,1) for some d ≥ N), and every "P.p% (n=N)" must equal N/cohort.
     Integer percentages for study data ("65%" when the table says "65.4%") always FAIL.
  3. Citations — anchored on the numbered reference list (contiguous 1..k): every 1..k must be
     cited in the text AND present in the list.
  4. Cross-references — every "Table N" / "Figure N" / "Table ESMk" cited must have a matching
     title paragraph.
  5. Placeholders / typos — no REF/DEF/TODO/TBD/XXX, no doubled words, no "word[12" (missing
     space before a citation), no "µg/kg*min" (asterisk unit).

Exit 0 = all pass. Non-zero = at least one FAIL (report printed). Wire before the No-AI-Trace gate.

Usage:
  python3 qc_numbers.py manuscript.docx [supplementary.docx ...]
"""

import re
import sys

try:
    import docx
except ImportError:
    print("qc_numbers: python-docx not installed", file=sys.stderr)
    sys.exit(2)


def _f(cell):
    m = re.match(r"\s*(\d+(?:\.\d+)?)", cell)
    return float(m.group(1)) if m else None


def _pct(cell):
    m = re.search(r"\(\s*(\d+(?:\.\d+)?)\s*%?\s*\)", cell)
    return float(m.group(1)) if m else None


def _ns(cell):
    m = re.search(r"\(?\s*n\s*=\s*(\d+)\s*\)?", cell)
    return int(m.group(1)) if m else None


def col_group_sizes(table):
    """Per-column n from the first row carrying ≥2 '(n=NNN)' cells, else None."""
    for row in table.rows[:3]:
        ns = [_ns(c.text.strip()) for c in row.cells]
        if sum(1 for x in ns if x) >= 2:
            return ns
    return None


def check_tables(doc, fails, tag):
    for ti, t in enumerate(doc.tables):
        ns = col_group_sizes(t)
        if not ns:
            continue
        idxs = [i for i, x in enumerate(ns) if x]
        total_i = None
        for i in idxs:
            others = [ns[j] for j in idxs if j != i]
            if others and ns[i] == sum(others):
                total_i = i
                break
        for row in t.rows:
            cells = [c.text.strip() for c in row.cells]
            lbl = cells[0] if cells else ""
            if "median" in lbl.lower() or "mean" in lbl.lower() or "±" in " ".join(cells):
                continue
            counts = {i: _f(cells[i]) for i in idxs if i < len(cells)}
            if not counts or any(v is None for v in counts.values()):
                continue
            if total_i is not None and total_i in counts:
                grp = sum(v for i, v in counts.items() if i != total_i)
                if grp != counts[total_i]:
                    fails.append(f"[{tag} table {ti}] '{lbl}': groups sum {grp:g} != total {counts[total_i]:g}")
            for i in idxs:
                if i >= len(cells):
                    continue
                p, c = _pct(cells[i]), counts.get(i)
                kn = re.match(r"\s*(\d+)\s*/\s*(\d+)\s*\(", cells[i])   # explicit "k/n (pct)": check against its own n
                if p is not None and kn:
                    k, d = int(kn.group(1)), int(kn.group(2)); exp = round(100 * k / d, 1)
                    if abs(p - exp) > 0.1:
                        fails.append(f"[{tag} table {ti}] '{lbl}' col{i} '{cells[i]}': {p} != {exp} ({k}/{d})")
                    continue
                if p is not None and c is not None and ns[i]:
                    exp = round(100 * c / ns[i], 1)
                    if abs(p - exp) > 0.1:
                        fails.append(f"[{tag} table {ti}] '{lbl}' col{i} '{cells[i]}': {p} != {exp} ({c:g}/{ns[i]})")


def _clean_denom(n, p):
    """True if p (1-dp %) is consistent with n over some integer denominator d >= n."""
    if p <= 0:
        return False
    d = round(100 * n / p)
    return d >= n and abs(p - round(100 * n / d, 1)) <= 0.1


def check_prose(text, cohort, fails):
    for m in re.finditer(r"(?<![.\d])(\d{2,4})\s\((\d{1,3})(?:\.(\d))?%\)", text):
        n = int(m.group(1)); dec = m.group(3) is not None
        p = float(m.group(2) + ("." + m.group(3) if dec else ""))
        if not dec:
            fails.append(f"[prose] '{m.group(0)}': integer % — use one decimal (e.g. {round(100*n/cohort,1)} if /{cohort})")
        elif not _clean_denom(n, p):
            fails.append(f"[prose] '{m.group(0)}': % has no clean integer denominator for count {n}")
    for m in re.finditer(r"(?<![.\d])(\d{1,3})(?:\.(\d))?%\s*\(n\s*=\s*(\d{2,4})\)", text):
        dec = m.group(2) is not None
        p = float(m.group(1) + ("." + m.group(2) if dec else "")); n = int(m.group(3))
        if not dec:
            fails.append(f"[prose] '{m.group(0)}': integer % — use one decimal ({round(100*n/cohort,1)})")
        elif abs(p - round(100 * n / cohort, 1)) > 0.1:
            fails.append(f"[prose] '{m.group(0)}': {p} != {round(100*n/cohort,1)} ({n}/{cohort})")


def check_citations(text, fails):
    listed = sorted(set(int(m.group(1)) for m in re.finditer(r"(?m)^\s*(\d{1,3})\.\s", text)))
    if not listed or listed[0] != 1:
        return
    mx = 1
    for i in listed:
        if i <= mx + 1:
            mx = max(mx, i)
        else:
            break
    # citation brackets only: digits/comma/space (an en-dash bracket like "[8–13]" is an IQR, not a cite)
    cited = set(int(x) for m in re.findall(r"\[([0-9,\s]+)\]", text)
                for x in re.findall(r"\d+", m) if int(x) <= mx)
    listed_set = {i for i in listed if i <= mx}
    mc = [i for i in range(1, mx + 1) if i not in cited]
    ml = [i for i in range(1, mx + 1) if i not in listed_set]
    if mc:
        fails.append(f"[citations] not cited in text: {mc}")
    if ml:
        fails.append(f"[citations] absent from reference list: {ml}")


def _norm(kind, num):
    k = "Figure" if kind.startswith("Fig") else kind
    return f"{k} {num.replace(' ', '')}"


def check_xrefs(all_text, defined, fails):
    seen = set()
    for m in re.finditer(r"\b(Table|Figure|Fig\.?)\s(ESM\s?\d+|\d+)", all_text):
        lab = _norm(m.group(1), m.group(2))
        if lab in seen:
            continue
        seen.add(lab)
        if lab not in defined:
            fails.append(f"[xref] cited '{m.group(1)} {m.group(2)}' has no matching title")


def check_typos(text, tag, fails):
    for pat, msg in [
        (r"\b(REF|DEF|TODO|TBD|XXX|FIXME)\b", "placeholder"),
        (r"\b(\w+)\s+\1\b", "doubled word"),
        (r"[A-Za-z]\[\d", "missing space before citation"),
        (r"µg/kg\*", "asterisk unit (use µg/kg·min)"),
    ]:
        hits = re.findall(pat, text)
        for h in list(dict.fromkeys(h if isinstance(h, str) else h[0] for h in hits))[:3]:
            fails.append(f"[{tag} typo] {msg}: '{h}'")


def main():
    if len(sys.argv) < 2:
        print("usage: qc_numbers.py manuscript.docx [supplementary.docx ...]", file=sys.stderr)
        return 2
    fails = []
    docs = [(p, docx.Document(p)) for p in sys.argv[1:]]
    cohort = 0
    defined = set()
    all_text_parts = []
    for _, d in docs:
        for t in d.tables:
            ns = col_group_sizes(t)
            if ns:
                cohort = max([cohort] + [x for x in ns if x])
        for p in d.paragraphs:
            m = re.match(r"^\s*(Table|Figure|Fig\.?)\s(ESM\s?\d+|\d+)", p.text)
            if m:
                defined.add(_norm(m.group(1), m.group(2)))
        all_text_parts.append("\n".join(p.text for p in d.paragraphs))
    joined = "\n".join(all_text_parts)
    main_text = all_text_parts[0]

    for i, (path, d) in enumerate(docs):
        tag = "main" if i == 0 else "supp"
        check_tables(d, fails, tag)
        check_typos(all_text_parts[i], tag, fails)
    if cohort:
        check_prose(main_text, cohort, fails)
    check_citations(main_text, fails)
    check_xrefs(joined, defined, fails)

    print(f"qc_numbers: {len(docs)} file(s), cohort n={cohort or '?'}")
    if fails:
        print(f"  FAIL ({len(fails)}):")
        for x in fails:
            print(f"    - {x}")
        return 1
    print("  PASS: table arithmetic, prose↔table %, citations, cross-refs, typos all consistent.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
