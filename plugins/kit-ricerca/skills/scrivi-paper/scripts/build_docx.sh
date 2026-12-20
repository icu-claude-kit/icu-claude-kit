#!/usr/bin/env bash
# build_docx.sh — render manuscript.md to a clean submission DOCX (house style) and scrub it.
#
# Usage:
#   build_docx.sh <manuscript.md> <out.docx> [author] [reference_doc.docx]
#
# House style: Times New Roman 12pt, double spacing, 2.5cm margins, justified body,
# each major section on a new page (page-break-before on section headings), line numbers ON
# by default at the side for peer review (toggle off only for a clean reading copy).
# Spacing/margins/justification/page-breaks come from the reference-doc template when provided;
# otherwise pandoc applies font + size and the docx skill can finish the layout.

set -euo pipefail

MD="${1:?manuscript.md required}"
OUT="${2:?output .docx required}"
AUTHOR="${3:-}"   # blank unless given
REFDOC="${4:-}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

mkdir -p "$(dirname "$OUT")"

if ! command -v pandoc >/dev/null 2>&1; then
  echo "pandoc not found. Use the anthropic-skills:docx skill to build the DOCX instead," >&2
  echo "then run: python3 \"$SCRIPT_DIR/scrub_docx_metadata.py\" \"$OUT\" --author \"$AUTHOR\"" >&2
  exit 3
fi

ARGS=(-o "$OUT" -V mainfont="Times New Roman" -V fontsize=12pt)
if [[ -n "$REFDOC" && -f "$REFDOC" ]]; then
  ARGS+=(--reference-doc="$REFDOC")
fi

pandoc "$MD" "${ARGS[@]}"
echo "built: $OUT"

# House style pandoc/template cannot apply: full-bordered tables (no shading), line numbers,
# section page breaks. Requires python-docx; best-effort so the build still completes without it.
# NOTE: the reference template must define the "Table" and "Compact" styles or pandoc tables
# collapse (columns stack); house_style_template.docx already does.
python3 "$SCRIPT_DIR/apply_house_style.py" "$OUT" || echo "warning: apply_house_style skipped (python-docx missing?)"

# Numeric-consistency gate. Recomputes every table % + count-column sum, prose↔table %,
# citation completeness, cross-refs and unit/placeholder typos. Non-zero exit halts the build.
# For the full check, pass the supplementary too: qc_numbers.py <main.docx> <supplementary.docx>
python3 "$SCRIPT_DIR/qc_numbers.py" "$OUT" || { echo "qc_numbers gate FAILED: fix the numbers (they trace to 02_analysis/tables/*.csv) and rebuild." >&2; exit 4; }

# Results-interpretation lint (WARN only — Results describe, interpretation goes in the Discussion).
# Non-blocking: prints any interpretive sentence in Results for human review.
python3 "$SCRIPT_DIR/lint_results.py" "$OUT" || true

# pandoc with --reference-doc carries over an EMPTY word/comments.xml from the template; the
# No-AI-Trace gate below reads that as "comment part present" and halts an otherwise clean build.
# Dropping the comment parts here is a no-op on a freshly rendered DOCX (it has no real comments).
python3 "$SCRIPT_DIR/accept_changes.py" "$OUT" || true

# No-AI-Trace gate. Detects any comment / tracked-change (via w:author) and AI strings; removes
# Office add-in (web-extension) parts. If it reports comments/revisions on a co-author-returned
# DOCX, run scripts/accept_changes.py first, then rebuild. Non-zero exit halts the build.
python3 "$SCRIPT_DIR/scrub_docx_metadata.py" "$OUT" --author "$AUTHOR"
echo "gate passed: $OUT is clean and ready for submission."
