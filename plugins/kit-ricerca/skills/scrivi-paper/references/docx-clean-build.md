# Clean DOCX Build + No-AI-Trace Gate

How `manuscript.md` becomes a submission DOCX with no trace of AI authorship. Runs only after the
No-AI-Trace Gate prerequisites in SKILL.md pass.

## House style (draft / revision format)

Classic submission format, applied at build:
- Times New Roman 12 pt
- Double line spacing
- 2.5 cm margins all sides
- **Body text justified** (both edges). Tables, captions, legends, footnotes, and references stay
  left-aligned.
- **Each major section starts on a new page.** Set page-break-before on every level-1 section
  heading (Abstract, Introduction/Background, Methods, Results, Discussion, Conclusions,
  Declarations, References, Tables, Figures) so Methods never begins at the foot of the
  Introduction. The title and author block share the first page; the Abstract opens page 2. Set the
  page break directly on each section-heading paragraph, not only via the Heading 1 style, so Word
  honours it regardless of style inheritance.
- **Supplementary material (Critical Care structure).** Build the supplement as a single "Additional
  file 1: Supplementary material" that opens with the paper title, then follows the Critical Care /
  BMC order: **Supplementary methods** (expanded methods, institutional practices), **Supplementary
  results** (robustness and secondary analyses), **Supplementary tables** (Table S1, S2, … in order,
  each with a title above and a legend/footnote below), **Supplementary figures** (Figure S1, S2, … in
  order, each with a legend). Do not scatter tables and prose together or carry a flat "list of
  supplementary items"; the ordered sections are the structure. Number tables and figures S1 upward in
  the order they are first cited in the main text.
- **Abbreviations lists (two, mandatory):** one at the **end of the Abstract** (abbreviations used in
  the abstract) and one at the **end of the article** in Declarations as "List of abbreviations" (all
  abbreviations in the main text). Each entry is the abbreviation and its expansion, comma-separated.
  This is separate from the per-table/per-figure abbreviation line; never omit either list.
- **Line numbers ON by default** (continuous, at the side): journals require them for peer review
  (most do, including Annals of Intensive Care and Critical Care). In the python-docx builder this is
  one switch (`LINE_NUMBERS`, default `True`); flip it off only when a clean reading / co-author copy
  without line numbers is wanted.
- Headings in Times New Roman bold
- Tables (Critical Care default): editable Word table objects, **no colour or shading**, **full
  gridlines** (all borders, 0.5 pt black, the standard clinical-journal style) through the
  final draft; **title bold above**, **legend italic below** ending with abbreviations as an italic
  line; an added table clones the existing analogous table's style. Outcomes never in Table 1.
  Figures referenced as "Fig. N". See `references/tables-figures-house-style.md`.
- **Title page (first page), default layout.** The first
  page carries, single-spaced and compact:
  1. **Title** centered, Times New Roman 16 pt bold.
  2. **Authors** centered, Times New Roman 12 pt italic, with superscript affiliation marks.
  3. **Affiliations** centered, Times New Roman 12 pt, one per line, each led by its superscript
     number.
  4. **Corresponding author block** (MANDATORY, never omit), left-aligned, each item on its own line:
     - `Corresponding author:` (label alone)
     - full name of the corresponding author
     - department and hospital/institute
     - university, postcode city, country
     - email
     Carry this same multi-line block in the manuscript markdown under `## Authors`, so the build
     reproduces it verbatim. Never submit a paper without it; if the manuscript lacks the block, add
     it before building.
  The Abstract begins on the next page (page-break-before on its heading). The body below the
  title page reverts to the double-spaced house style.

This is the working format through co-author revision. **Manuscript matching** (a separate mode)
re-formats to the target journal's profile once the science is locked.

## Build steps

1. **Resolve placeholders.** No `[N: topic]` reference placeholders remain (see
   `references-endnote.md`). No `TODO`/`XXXX`/`[ ]` markers in the body.
   **No `---` / `***` horizontal-rule separators between sections**, headings delimit sections, so
   never author a horizontal rule as a divider (it renders as a literal "---" line in Word). The
   builder strips any horizontal rule as a safety net, but keep them out of the source.
2. **Render** `manuscript.md` → `submission/<paper>_final.docx`.

   Preferred (pandoc, with numbered Vancouver from RIS when not using a reference manager plugin):
   ```bash
   pandoc manuscript.md -o submission/<paper>_final.docx \
     -V mainfont="Times New Roman" -V fontsize=12pt \
     --reference-doc=<house_style_template.docx>   # carries spacing, margins, justified body, section page breaks; line numbers on by default (patch the template's sectPr if it still lacks them)
   ```
   If a reference-doc template is not available, the `anthropic-skills:docx` skill can build the
   DOCX and apply TNR 12, double spacing, 2.5 cm margins, justified body, a page break before each
   major section, and the default title-page layout directly. Line numbers are on by default (toggle
   off only for a clean reading copy).

3. **Embed figures and tables** from `02_analysis/figures/_figure_manifest.md` and
   `02_analysis/tables/*.csv`. Verify every in-text Table/Figure citation resolves to a rendered
   caption (no dangling references).

4. **Scrub metadata + scan for AI traces (the gate):**
   ```bash
   python3 "${CLAUDE_SKILL_DIR}/scripts/scrub_docx_metadata.py" \
     submission/<paper>_final.docx --author "<Author Name>"
   ```
   The script: sets creator/lastModifiedBy to the author, neutralizes `Application`/company/
   manager in `docProps/app.xml`, clears AI strings from `core.xml`, scans every `word/*.xml`
   and `docProps/*.xml` for `Claude|Anthropic|GPT|Copilot|Gemini|language model`, and detects
   comments / tracked changes. It also strips invisible Unicode watermark characters (zero-
   width chars, bidi overrides, Unicode Tag block steganography, variation selectors) from
   every `word/*.xml` part, and strips EXIF/IPTC/XMP/ICC/C2PA metadata from every embedded
   image under `word/media/` by fully re-encoding it from raw pixels, both auto-fixed, not
   gate failures. It exits non-zero only if a visible AI string or a comment/track-change is
   found. A non-zero exit HALTS the build.

## Opens-cleanly gate (schema validity)

When a builder writes raw OOXML (e.g. manual table borders, line numbering), the child
elements of `tblPr`, `tblBorders`, `tcPr`, `sectPr`, and `pPr` must follow the CT_* schema order, or
Word shows "unreadable content, recover?" on open even though the XML is well-formed. Two traps
that bit us: `tblBorders` must sit **before** `tblLook` inside `tblPr` (insert, don't append), and
the borders inside `tblBorders` go **top, left, bottom, right, insideH, insideV** (not top, bottom,
left…). After every build, validate ordering (parse each part, check child sequence against the
canonical CT_* lists) and open the file once in Word. Prefer python-docx's `get_or_add_*` /
`insert_element_before` helpers over bare `.append()` for these elements.

## Raw-XML text edits (escaping)

When fixing `word/document.xml` (or any part) by direct text search/replace instead of
python-docx, e.g. a targeted in-place correction on an already-built manuscript, any literal
`<`, `>`, or `&` in the replacement text breaks the XML markup and produces a file that fails to
open. This bites specifically on statistical notation: `p<0.05`, `p>0.05`, comparison operators in
inequalities. Always escape before inserting into raw XML: `<` → `&lt;`, `>` → `&gt;`, `&` →
`&amp;`. Validate the part re-parses as XML before repackaging the docx.

## In-place edits of an existing DOCX (any official document, not only manuscripts)

The same rules hold for a co-author's draft, a clinical procedure, a CV or an institutional form.

- Keep a dated backup beside the file before the first change, and check for a Word lock file
  (`~$<name>.docx` in the same folder): if it exists, the user has the file open, so stop and ask
  them to close it, or one save will wipe the other.
- Never pass a DOCX with images or logos through a format conversion for a text change: a
  `textutil` round trip took a CV from 2 MB to 9 KB and lost logos and photo. Edit in place with
  python-docx on the part that needs it, or in Word. A binary `.doc` (e.g. Europass CV) goes
  through `soffice --convert-to docx`, then python-docx cloning the existing paragraphs, then a
  PDF render to check dates and page count.
- Repackaging: do not reuse the original `ZipInfo` objects with their flags (wrong CRC). Rebuild
  the zip with `writestr` by name, copy every other part unchanged, change only the part you
  edited.
- Verification needs three checks together, not a visual open alone: every XML part well-formed;
  the file opens without exceptions in python-docx (a stricter parser than `textutil`); a
  byte-level diff against the backup showing that only the intended part (e.g.
  `word/document.xml`) changed. Then render to PDF and read it page by page: untouched sections
  intact, existing numbering not interrupted.

## No-AI-Trace checklist (must all hold)

- [ ] No AI/LLM disclosure paragraph in the body (disclosure OFF by default).
- [ ] `scrub_docx_metadata.py` exits 0 (clean metadata, no AI strings, no comments/track-changes).
- [ ] Author = the user (and co-authors), never "Claude"/"Anthropic".
- [ ] No `qc/` artifact, pipeline log, or `00_SAP.md` inside `submission/`.
- [ ] `/humanize` density < 2.0 patterns / 1000 words; banned-vocabulary grep clean.

Surface once, neutrally: journal AI-use policies vary (ICMJE asks for disclosure of AI writing
assistance). Whether to disclose is the user's call. Do not re-ask.

## Manuscript matching (post-revision)

When the user says "adattiamo al journal X": load journal X's profile and re-render with its
font, spacing, margins, table style, reference style, and word/abstract limits. Re-run the scrub
script on the new DOCX.
