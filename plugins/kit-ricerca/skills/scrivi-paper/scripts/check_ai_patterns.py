#!/usr/bin/env python3
"""No-AI-Trace gate — single entry point for every anti-AI check on a manuscript.

Canonical rule: references/anti-ai-rules.md (in this skill)

Runs the three probes in this folder (they hold the tuned allow-lists — ORCID
numbers, affiliation dashes, figure captions, statistical symbols, Latin terms) and
adds the two checks that lived only in prose:

  BANNED_VOCAB   (Major) — the AI vocabulary list, in one place instead of three
  EM_DASH_PROSE  (Major) — prose em-dashes, zero-tolerance, allow-listed contexts excluded

Exit codes: 0 = no Major, 1 = at least one Major, 2 = usage/IO error.
Minor findings never change the exit code; they print and land in the JSON.

Usage:
    check_ai_patterns.py --manuscript manuscript.md            # report
    check_ai_patterns.py --manuscript manuscript.md --strict   # gate (exit 1 on Major)
    check_ai_patterns.py --manuscript manuscript.md --out qc/no_ai_trace.json
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

PROBE_DIR = Path(__file__).resolve().parent
PROBES = [
    ("classical-style", "check_classical_style.py", ["--em-dash-max", "0"]),
    ("emphasis-density", "check_emphasis_density.py", []),
    ("editorial-impression", "check_editorial_impression.py", []),
]

# The authoritative banned-vocabulary list. Prose files cite this constant; they
# must not keep their own copy — three hand-maintained copies is what this gate replaces.
BANNED_VOCAB = [
    "pivotal", "crucial", "crucially", "delve", "delves", "foster", "fosters",
    "enhance", "enhances", "enhanced", "showcase", "showcases", "underscore",
    "underscores", "underscoring", "tapestry", "vibrant", "realm", "intricate",
    "nuanced", "leverage", "leverages", "leveraging", "evolving", "robustly",
    "pave the way", "paves the way", "shed light", "sheds light", "deep dive",
    "game-changer", "game changer", "at its core", "it is worth noting",
    "it's worth noting", "in today's", "when it comes to", "the landscape of",
    "navigate the", "navigating the", "unpack the", "testament to",
    "plays a vital role", "plays a key role", "highlighting the",
    "emphasizing the", "showcasing the", "underscoring the",
]
# Words above that are legitimate in a clinical/statistical sentence when used
# in their technical sense; skipped when they appear in these fixed collocations.
VOCAB_EXCEPTIONS = [
    "robust standard error", "robust standard errors", "robust variance",
    "robust regression", "sandwich estimator", "enhanced recovery",
    "contrast enhancement", "contrast-enhanced", "enhancement pattern",
]

FENCE_RE = re.compile(r"```.*?```", re.S)
INLINE_CODE_RE = re.compile(r"`[^`\n]+`")
TABLE_ROW_RE = re.compile(r"^\s*\|.*\|\s*$", re.M)
REF_SECTION_RE = re.compile(r"^#+\s*(references|bibliography)\b.*?(?=^#|\Z)",
                            re.M | re.I | re.S)


def strip_noncounting(text: str) -> str:
    """Drop code, tables and the reference list — none of it is authored prose."""
    text = FENCE_RE.sub(" ", text)
    text = REF_SECTION_RE.sub(" ", text)
    text = TABLE_ROW_RE.sub(" ", text)
    text = INLINE_CODE_RE.sub(" ", text)
    return text


def check_vocab(text: str) -> list[dict]:
    prose = strip_noncounting(text).lower()
    for exc in VOCAB_EXCEPTIONS:
        prose = prose.replace(exc, " ")
    hits = []
    for term in BANNED_VOCAB:
        pattern = re.compile(r"(?<!\w)" + re.escape(term) + r"(?!\w)")
        n = len(pattern.findall(prose))
        if n:
            hits.append({"term": term, "count": n})
    if not hits:
        return []
    hits.sort(key=lambda h: -h["count"])
    return [{
        "verdict": "BANNED_VOCAB",
        "severity": "Major",
        "action": "REPLACE",
        "count": sum(h["count"] for h in hits),
        "terms": hits,
        "note": ("Replace each with the plain word. The list lives in "
                 "check_ai_patterns.py::BANNED_VOCAB — edit it there, nowhere else."),
    }]


def render(result: dict) -> str:
    lines = [f"No-AI-Trace gate — {result['manuscript']}", ""]
    if not result["findings"]:
        lines.append("  clean: no Major, no Minor")
        return "\n".join(lines)
    for f in result["findings"]:
        sev = f.get("severity", "Minor")
        src = f.get("source", "gate")
        lines.append(f"  [{sev:<5}] {f['verdict']}  ({src})")
        if f["verdict"] == "BANNED_VOCAB":
            worst = ", ".join(f"{h['term']}×{h['count']}" for h in f["terms"][:8])
            lines.append(f"          {worst}")
    lines.append("")
    lines.append(f"  Major: {result['major']}   Minor: {result['minor']}")
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description="No-AI-Trace gate (canonical anti-AI check).")
    ap.add_argument("--manuscript", required=True)
    ap.add_argument("--out", help="write JSON artifact to this path")
    ap.add_argument("--strict", action="store_true", help="exit 1 if any Major")
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args()

    path = Path(args.manuscript)
    if not path.exists():
        print(f"manuscript not found: {path}", file=sys.stderr)
        return 2
    text = path.read_text(encoding="utf-8")

    findings = []
    for name, script, extra in PROBES:
        spath = PROBE_DIR / script
        if not spath.exists():
            findings.append({"verdict": "PROBE_MISSING", "severity": "Major",
                             "source": name, "note": f"{spath} not found"})
            continue
        proc = subprocess.run(
            [sys.executable, str(spath), "--manuscript", str(path), "--quiet", *extra],
            capture_output=True, text=True)
        # Each probe prints its own table to stdout; we re-run it for JSON via --out
        # only when asked. Parse its findings from the JSON artifact it can emit.
        tmp = path.parent / f".{script}.gate.json"
        subprocess.run(
            [sys.executable, str(spath), "--manuscript", str(path), "--quiet",
             "--out", str(tmp), *extra],
            capture_output=True, text=True)
        if tmp.exists():
            try:
                data = json.loads(tmp.read_text(encoding="utf-8"))
                for f in data.get("findings", data.get("claims", [])):
                    f["source"] = name
                    f.setdefault("severity", "Minor")
                    findings.append(f)
            except json.JSONDecodeError:
                findings.append({"verdict": "PROBE_UNPARSEABLE", "severity": "Minor",
                                 "source": name})
            tmp.unlink()
        elif proc.returncode == 2:
            findings.append({"verdict": "PROBE_ERROR", "severity": "Major",
                             "source": name, "note": proc.stderr.strip()[:300]})

    for f in check_vocab(text):
        f["source"] = "vocab"
        findings.append(f)

    # Em-dash: the probe runs at threshold 0, so any prose em-dash it reports is Major here.
    for f in findings:
        if f.get("verdict") == "EM_DASH_OVERUSE":
            f["severity"] = "Major"
            f["verdict"] = "EM_DASH_PROSE"

    major = sum(1 for f in findings if f.get("severity") == "Major")
    minor = len(findings) - major
    result = {"manuscript": str(path), "findings": findings,
              "major": major, "minor": minor,
              "verdict": "FAIL" if major else "PASS"}

    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(json.dumps(result, indent=2), encoding="utf-8")
    if not args.quiet:
        print(render(result))
    return 1 if (args.strict and major) else 0


if __name__ == "__main__":
    sys.exit(main())
