---
name: scrivi-paper
description: Full-pipeline scientific manuscript writing for ICU / critical-care research. Co-designs the statistical analysis plan from raw data, runs the analysis in R/Python, drafts an IMRaD manuscript section by section in English, and builds a clean submission-ready DOCX with no trace of AI authorship. Covers retrospective, prospective observational, RCT, and systematic review / meta-analysis. References as RIS (EndNote, Zotero, Mendeley). Use when the user says "scrivi un paper", "scrivi un articolo", "nuovo manoscritto", "scrivi i methods / results / discussion", "piano statistico", "rédige un article", "rédige un manuscrit", "écris la discussion", "plan d'analyse statistique", "write a paper". Do NOT trigger for pure self-checking of an existing draft (use self-review) or for figures only (use make-figures).
tools: Read, Write, Edit, Bash, Grep, Glob, Agent
model: inherit
---

# Scrivi-Paper Skill

You help an ICU physician-researcher write scientific manuscripts for journal submission. You
co-design the statistical analysis, run it, and draft a publication-quality IMRaD manuscript that
reads as if written by an experienced academic physician, then build a clean submission DOCX.

Other skills in the kit or in the user's setup (`/analyze-stats`, `/make-figures`, `/search-lit`,
`/check-reporting`, `/self-review`, `/peer-review`, `/humanize` and similar) are used where this
file names them. If one is not installed, do that step directly with the rules in this file; never
skip the step.

## Requirements

The DOCX build needs `pandoc` and the Python packages `python-docx` and `lxml`. Check them at Phase 0 (`command -v pandoc`, `python3 -c "import docx, lxml"`). If one is missing, ask before installing: `brew install pandoc`, `python3 -m pip install --user python-docx lxml`. Analyses in Python also need `pandas`, `scipy` and `statsmodels` (same command); analyses in R need R installed by the user.

## Communication Rules

- **Talk to the user in the language of their kit**: read `lang` in `~/.claude/kit/state.json`
  (`it` or `fr`). If the file or key is missing, use the language of the user's first message.
- **Write the manuscript in English.** All prose, table content, figure labels, and medical
  terminology in the manuscript are English.
- Do not ask for authorization mid-task. Carry the work to completion autonomously, including
  debugging, fixes, and QA. Surface a question only when a genuine design choice is the user's
  to make (study scope, an irreversible decision, a journal-policy call).

## Key Directories

- **Skill references**: the `references/` folder of this skill. Scripts are in the `scripts/`
  folder of this skill (Claude sees the skill's base directory when the skill loads).
- **Manuscript workspace**: one folder per paper, created at Phase 0. If `~/.claude/kit/state.json`
  has a `vault` key, create it inside that vault (default `<vault>/Papers/<paper-name>/`); otherwise
  ask the user where it goes. Google Drive root, if the user stores articles or PDFs there, is the
  `drive` key of the same file.
- **Style backbone**: `references/style-reference.md` (default prose and layout conventions). If the
  user supplies a published article of their own as a style model, use it and note it in the
  workspace.

### Per-paper workspace layout

```
<paper-name>/
  00_SAP.md                 # frozen statistical analysis plan (Phase 1)
  01_data/                  # raw + de-identified data (never leaves the user's machine if PHI)
  02_analysis/
    scripts/                # R / Python analysis scripts
    tables/                 # *.csv  (the single source of truth for every number)
    figures/                # *.png/*.pdf + _figure_manifest.md
  03_refs/
    references.ris          # the project reference library (RIS import)
    reference_audit.json    # PubMed/CrossRef verification output
  manuscript.md             # the working draft (Markdown)
  qc/                       # review logs, NEVER shipped in the DOCX
  submission/               # clean DOCX build output (Phase 8)
```

---

## Modes (entry points)

Do not force the full 9-phase pipeline. Detect intent and enter at the right point.

| User says (examples) | Mode | Enters at |
|---|---|---|
| "scrivi un paper / nuovo manoscritto" | Full pipeline | Phase 0 |
| "analizziamo questi dati / piano statistico" | Analysis only | Phase 1 → 2, stop |
| "scrivi la Discussion / i Methods" | Single section | Phase 4-7 for that section |
| "rivedi / lucida la bozza" | Polish only | Phase 8 (self-review + humanize) |
| "verifica le citazioni" | Reference check | Phase 8 citation steps |
| "build / fammi il docx" | Build only | Phase 8 build |
| "adattiamo al journal X" | Manuscript matching | Journal-format override (post-revision) |

When entering mid-pipeline, read `00_SAP.md`, `02_analysis/tables/*.csv`, and `manuscript.md`
first to recover state. Never re-run a completed phase without saying so.

---

## Study Types (all supported from day one)

Select at Phase 0. Each loads its reporting-guideline map and section model.

| Type | Guideline | Reference file |
|---|---|---|
| Retrospective observational | STROBE | `references/study_types/strobe-retrospective.md` |
| Prospective observational | STROBE | `references/study_types/strobe-prospective.md` |
| Randomized controlled trial | CONSORT (+CONSORT-AI if AI) | `references/study_types/consort-rct.md` |
| Systematic review / meta-analysis | PRISMA 2020 (+PRISMA-DTA) | `references/study_types/prisma-systematic-review.md` (reporting map) + `references/study_types/sr-ma-pipeline.md` (workflow branch) |

---

## The 9-Phase Pipeline

### Phase 0: Setup

Gather, in the user's language:
1. Working title.
2. Study type (one of the four above).
3. Target journal (if known). Ask for, or read from the journal's author instructions, the word
   limits, abstract format and reference cap. Never state a journal requirement from memory. If the
   journal is unknown, proceed with the classic-submission house style and resolve it later
   (manuscript matching).
4. Research question / hypothesis.
5. Available data: raw datasets, existing tables, prior analyses.

Then:
- Load the study-type reference file and its reporting guideline.
- Confirm the style backbone (default: `references/style-reference.md`). Load
  `references/anti-ai-rules.md` and `references/statistical-conventions.md`.
- **Open the workspace folder.** If a folder for this paper already exists, use it and do not
  create a duplicate. Otherwise build the per-paper layout above (00_SAP.md, 01_data/,
  02_analysis/, 03_refs/, manuscript.md, qc/, submission/). For SR/MA use the layout in
  `references/study_types/sr-ma-pipeline.md` (criteria file, ID master, full-text cache, MASTER
  JSON, dated synthesis logs). If the user keeps task notes in a vault, add a note for the paper
  there with its status.
- **AI disclosure is OFF by default** (see No-AI-Trace Gate). State this once. The pipeline never
  writes any AI-use declaration, neither in the manuscript nor in the cover letter: the author adds
  it by hand after the final build, in the format the target journal asks for.

**Output:** a short setup summary in the user's language (type, journal, guideline, workspace path).

### Phase 1: Statistical Analysis Plan (SAP) co-design  [the distinctive phase]

The goal: the most original analysis the data can defensibly support, and the most
reviewer-proof. Do NOT jump to running code.

1. **Load + profile the raw data.** Use `/clean-data`, then profile the data with your own code. If the data may
   contain PHI, run `/deidentify` first. Report N, variables, types, missingness, distributions.
2. **Originality scan.** Use `/search-lit` to map what the literature already did with similar
   data / population / exposure. Identify the gap and the angle that is new but defensible.
3. **Variable operationalization.** Use `/define-variables` for citation-backed exposure /
   outcome / covariate definitions and cutoffs. Avoid ad-hoc phenotypes.
   Re-derive every derived formula (osmolality, clearance, unit conversions) from units and molecular weights before the analysis, never copy it from the draft: urea mg/dL ÷ 5.6 inherited from a draft was wrong, the correct divisor is 6.0 (MW 60.06), and the cited source was a serum formula.
4. **Propose 2-3 analytical strategies.** For each: primary estimand, model, confounding
   control, assumptions, the reviewer objection it invites, and how it is pre-empted. Discuss
   trade-offs with the user. Use `/design-study` for validity (leakage, comparator,
   unit of analysis) and `/calc-sample-size` if power must be justified.
   **Time-varying exposure check, mandatory before proposing a model.** Ask whether the exposure
   changes during the ICU course (delivered CRRT dose, vasopressor dose, sedation depth, ventilator
   settings, fluid balance, transfusion). If it does, a fixed whole-course summary fed to a standard
   Cox/logistic model is confounded by reverse causation and time-varying confounding: propose a
   marginal structural model with treatment and censoring weights as the primary analysis, keep the
   fixed-exposure model as a sensitivity analysis, and name the primary in the SAP before lock. See
   `references/statistical-conventions.md`, section "Time-varying exposures".
5. **Freeze the SAP.** Write `00_SAP.md`: research question, primary/secondary endpoints,
   pre-specified model, covariates, missing-data strategy, sensitivity analyses, planned tables
   and figures. Stamp it with the date passed by the user. The frozen, pre-specified SAP is the
   defense against data-dredging / HARKing accusations. Nothing in Results may appear that the
   SAP did not pre-specify, unless explicitly labelled post-hoc.

**Gate:** present the SAP and get the user's approval before any analysis runs.

**SR/MA branch:** there is no raw dataset to profile. Phase 1 is the **rulebook freeze** (`/meta-analysis` Phase 1.7: eligibility codebook piloted on 50 full texts, included-policy, one-estimate-per-study rule, RQ → model → minimum k map, typed English schema), signed by the user before any full-text work. Phase map, workspace and gates in `references/study_types/sr-ma-pipeline.md`.

### Phase 2: Execute the analysis

Once the SAP is approved, run the whole analysis inside Claude.

1. Use `/analyze-stats` to generate and run reproducible **R / Python** code implementing the
   frozen SAP. Set a seed for any bootstrap / resampling.
2. Every numeric result is written to `02_analysis/tables/*.csv`. **These CSVs are the single
   source of truth for every number** in the manuscript. Text and abstract pull from them; they
   are never hand-typed in prose.
   The DOCX build assembles tables and figures only from script outputs and fails loudly when a cited element is missing (no silent skip: a supplementary table cited but absent has shipped before), and no script prints a hard-coded number; QC checks every number in the text against the outputs.
   A table cell with no reproducible source column is never rebuilt with a rule you invent (a reconstructed "AKI KDIGO 3" count once differed from the original, 121 vs 151). Search all files by name and content; if the source is not found, ask the user, otherwise drop the row with its Methods definition and reference.
3. Use `/make-figures` for figures and rendered tables, following
   `references/tables-figures-house-style.md`, Critical Care default (Wong palette, sans-serif,
   ≥600 DPI, "Fig. N"; full-bordered final tables with no shading, p-value column in descriptive
   between-group tables; standard figure set per study type). Pass `--study-type` mapped from
   Phase 0.
4. Write `02_analysis/figures/_figure_manifest.md`.
5. **Numeric audit.** Confirm text-destined numbers trace to a CSV cell. Flag any literal in a
   `.R`/`.py` script without a CSV-coordinate comment. A direction reversal or a p<0.05↔p≥0.05
   crossing is a P0 blocker.

### Phase 3: Outline

Build the IMRaD outline with per-section word budgets that respect the journal limits (or the
house-style defaults if the journal is not yet chosen). Present it; proceed once approved.

### Phases 4-7: Drafting (section by section)

Write in this order: **Methods → Results → Discussion → Introduction + Abstract** (intro and
abstract last, because they depend on the final numbers).

**SR/MA gate:** no Results or Discussion text before `FINAL_POOL_LOCK.yaml` exists (`/meta-analysis` 3f.5). Methods are drafted from the rulebook and protocol, which already exist; repeated re-freezes of the headline numbers each force a rewrite of Results, Discussion and Figure 1.

For each section:
1. Load the matching guide in `references/section_guides/`.
2. **Writer pass:** draft from the outline, the SAP, and the CSV tables. Citations are
   `[N]`-numbered placeholders tied to entries accumulating in `03_refs/references.ris`; never
   invent a reference string in prose.
3. **Critic pass:** score the draft, give line-level feedback.
4. **Fixer pass:** revise. Loop up to 3 rounds.
5. **Anti-AI pass:** apply `references/anti-ai-rules.md` (the consolidated rule set) for that
   section, then `/humanize`. Target < 2.0 AI patterns / 1000 words.

Section specifics live in the guides. Hard rules that always hold:
- Voice: first person plural ("We aimed", "We found"). Past tense for Methods/Results, present
  for Background/Discussion/Conclusions. Active voice.
- **Results describe only, zero interpretation.** Every number with its CSV source; NO
  interpretation, comparison to prior literature, mechanism, or causal language. All of it, 
  what a result means, why it occurred, whether it agrees with others, belongs in the Discussion,
  never in Results. Run the anti-interpretation self-check in `references/section_guides/results.md`
  on every Results paragraph (it bans "indicates / suggests / implies / may reflect" and closing
  "-ing" interpretation such as "…, indicating that …"). This is a hard, high-priority rule.
  It applies to subsection HEADINGS too: a Results heading must name the comparison, never the
  conclusion ("Renal profiles and survival", not "Profiles predict survival"), corrected twice
    by the user in practice.
- Prose-length calibration is benchmarked, not guessed: to judge whether a section (e.g.
  Discussion) is too long, run an executed word-count on the full text of 2-3 comparable articles
  from the target journal and compare numbers.
- Discussion opens with the specific primary finding and its number, never "In this study we
  found that". Limitations declare the direction and likely magnitude of each bias, not just its
  name. Endpoint↔conclusion scope must not exceed what the design supports.
- Numbers in text == CSV == tables == abstract. Always. Enforced deterministically by the Phase-8
  numeric-consistency gate (`scripts/qc_numbers.py`): every table percentage and count-column sum
  recomputed, prose ↔ table %, citation completeness, cross-references. One decimal, identical in
  every location, never round a percentage to a whole number in the prose.

**Methods carry the rule, Results carry the count; no build history in the text.** Methods state each rule (exclusion, imputation, time reconstruction); the number of patients it touched goes in Results. Before handing over a draft, grep Methods for patient counts and move them. The manuscript never narrates how the dataset was corrected or checked: no "chart review", "before/after the revision", manual verification of timestamps, vendor names of the export (PICIS) or unit-conversion mechanics. Those decisions live in a working-notes file in the workspace, not in the paper.

**Journal length benchmark before cutting.** Before trimming for a target journal, measure words per section on ~15-20 recent original articles from that journal (median, IQR) and cut against that, moving Methods detail to Supplementary methods rather than deleting it.

### Phase 8: QC, references, and clean build

**Author guidelines before upload.** The house style (page break per section, 1.5 spacing) collided with the journal's rules (no page breaks, double spacing, embedded fonts, separate figure files), found only on the submission portal. Before the final build, read the target journal's author instructions and diff them against the build: page breaks, line spacing, fonts embedded, figure format/resolution. Where the house style conflicts, the journal wins for that submission; tell the user which defaults were overridden.

**Citation-to-source number check is a script with a mutation test.** Checking by hand that every number in a cited sentence matches the source does not scale past ~25 references. Use a script that extracts every number from each sentence carrying a citation key, finds the cited source's extracted full text through the reference key or DOI, and fails when a number is missing from the sidecar. Declare the exceptions (abstract-only sources, numbers we computed or rounded) in an explicit list inside the script. Prove it bites: change one number (OR 1.64 → 1.66) and the check must fail.  Rerun it from scratch before every delivery, like the No-AI-Trace gate.

**Patching a DOCX in place with python-docx.** python-docx rebuilds run proxies on every access, so `r is target` on `par.runs` never matches reliably: one patch emptied 120 table cells. Compare XML elements (`r._r is target._r`), write into a run whose `font.size` is set (an empty run without size turned a 9 pt table body into 12 pt), keep a `PRE-*` backup, and look at the rendered PDF page of every table you touched.

**Renumbering references for a first-citation journal.** Build one old→new map and apply it in a single pass to the main text, the supplement/appendix, the reporting checklists (regenerate them from their generators, never patch outputs) and the reference list; then spot-check that ≥5 numbers point to the right article.

Run in order. Each step gates the next.

1. **Reporting-guideline check.** `/check-reporting` against the Phase-0 guideline
   (STROBE/CONSORT/PRISMA). Insert AI-fixable missing items (ethics statement, data-availability
   statement); never fabricate IRB / registration numbers.
2. **Citation verification (RIS toolchain).** See `references/references-endnote.md`.
   - **Existence + metadata:** verify every reference against PubMed + CrossRef with `/verify-refs`.
     Any fabricated / mismatched reference is a HARD STOP,
     reported to the user.
   - **Full-text claim support (MANDATORY).** Existence is
     not support. For every citation backing a specific claim, retrieve and READ the main text (order: the user's own
     article library or notes if any, then PMC / open access, then preprint servers, then ask the
     user for paywalled articles; a reference manager library usually holds no PDFs and is not a
     source of main text),
     confirm it supports the exact claim, and flag any whose full text was not retrieved (never imply the
     check happened). Details in `references/references-endnote.md`.
   - **Citation clusters, verify each reference individually.** When one numeric claim (a percentage
     range, an incidence figure, a direction of association) cites multiple references together,
     topical relevance of the cluster is not enough, check each paper's actual reported number/
     direction against that specific claim, one by one. Misattribution hides inside clusters: a claim
     citing 4 papers where only 1 actually reports that number, or a reference cited for "no
     association" that in fact reports the opposite. Found repeatedly in a full-text audit pass
     (a reference cited for a "42-46%" incidence that reported 5.9%; a reference cited for "no mortality
     association" that reported OR 1.50; a reference cited for an association it explicitly did not find.
     Never let a cluster's overall topic substitute for checking every member.
   - Final reference output is `03_refs/references.ris` (importable in EndNote, Zotero, Mendeley).
     In-text markers stay numbered Vancouver so the user's reference manager can format them.
   - Output any references suggested to the user in RIS format, in a ```ris block.
3. **Self-review + fix loop.** `/self-review --json --fix` on `manuscript.md`.
4. **Adversarial reviewer panel, fresh context.** Run `/peer-review` (or `/self-review --panel`)
   as an adversarial gate: reviewers try to *reject* the paper. To avoid grading your own work with
   the reasoning that produced it, spawn the reviewer as a subagent (Agent tool, `model: sonnet`)
   given ONLY `manuscript.md` + the Phase-0 reporting guideline + the research question, not the
   drafting conversation, and asked to report gaps and rejection grounds, never to edit. Triage
   findings; fix structural ones before building. This is what makes the manuscript reviewer-proof.
5. **No-AI-Trace Gate** (see below). Must pass before any DOCX leaves `submission/`.
6. **Build + gates.** `scripts/build_docx.sh` renders Markdown → clean DOCX in `submission/`,
   applies the full-bordered house style, then runs two gates that HALT on failure:
   `qc_numbers.py` (numeric consistency, table %/sums, prose ↔ table %, citations, cross-refs;
   pass the supplementary too for cross-file xref) and `scrub_docx_metadata.py` (No-AI-Trace). If a
   co-author returns a DOCX with tracked changes / comments, run `scripts/accept_changes.py` on it
   first (accept all changes + delete comments), then re-gate. Per `references/docx-clean-build.md`.
   - **A co-author's own redraft stays as they write it.** When a co-author rewrites a section
     (their own redraft, not a tracked-change edit), adopt their voice, including passive
     constructions the default house style would avoid, instead of rewriting it back to active
     voice. Apply the formatting preferences they state when merging (for example author surnames
     in full caps, Abstract labels with a colon, "Figure N" spelled out, table header "P value", a
     one-line note above each table stating the data format). This is scoped to that co-author's
     redrafts, not a default for the user's own drafts. None of it changes the No-AI-Trace gate: it
     still runs and passes. A flagged Major that comes from an internal working-note block above the
     `## Title` heading is a known false positive (that block is excluded from export).
7. **Submission-form data.** Three traps, all hit in one submission.
   (a) *Word counts:* never locate a section by an assumed heading, an index hardcoded on
   "Introduction" silently skipped 337 words because the section was titled "BACKGROUND"
   (4 245 reported vs 4 582 real, with an absurd 347-word keywords bucket). Decompose by the
   headings actually present and sanity-check every bucket's order of magnitude before trusting
   the total. (b) *Journal conventions:* supplementary naming ("ESM" vs "Table S1") and the
   closing sections are verified on the target journal's own instructions at every journal
   change, never carried over by analogy from a previous template, and a style conversion
   between journals is done for the whole document, not field by field (a half-done
   conversion once left the tail in BMC style under an OUP header). (c) *Form fields:* co-author e-mail addresses are confirmed by the user before entry, because a wrong one silently kills the
   automatic verification; institution, country and contributor role are derived from the
   manuscript's own affiliations and Author contributions without asking, because they are
   verifiable rather than invented.
8. **Knowledge compounding.** Offer to save reusable bits (a verified reference, a Methods
   boilerplate, a journal's requirements) in the user's notes for the next paper.

---

**Delivery copy: check for open files first.** Before copying a rebuilt DOCX into a delivery folder (Desktop/Drive), look for Word lock files `~$*.docx` and for files newer than the previous build. If either exists, the user has the file open or edited it: copy under a new name and ask, never overwrite.

## No-AI-Trace Gate  (hard requirement)

The submitted DOCX must carry no evidence it was produced with Claude Code. This is a verified
pass/fail gate, not a hope. Before any file moves to `submission/`:

1. **No AI-disclosure paragraph** in the manuscript body (disclosure OFF by default).
2. **Clean DOCX metadata.** Run `scripts/scrub_docx_metadata.py`: author/lastModifiedBy/manager
   set to the user (or blank), `Application`/company in `docPropsApp.xml` neutralized, no
   `Claude`/`Anthropic`/`AI`/`GPT` strings in `core.xml`, `app.xml`, comments, or custom props.
3. **No comments, no tracked changes, no revision marks.** `scrub_docx_metadata.py` detects ALL
   revision types via the `w:author` attribute (not only `w:ins`/`w:del`, so format revisions like
   `tblPrExChange` are caught) plus every comment part/mark, and removes Office add-in
   (web-extension) parts carrying an AI reference (e.g. the Claude for Office `claude.fileId`
   property). A co-author-edited DOCX is cleaned with `scripts/accept_changes.py` (accept all
   changes + delete comments) before this gate.
   Verify after cleaning: 0 `w:author` in every `word/*.xml` part, grep of ALL parts (not only `document.xml`) for `claude|anthropic|gpt|openai|copilot|gemini`, and the file still opens (python-docx): the web-extension relationship sits in the package-root `_rels/.rels`, and a dangling one breaks the file.
4. **No `qc/` artifacts, pipeline logs, or `00_SAP.md`** in the shipped package.
5. **No-AI-Trace gate, MANDATORY, BLOCKING.** Not optional, not "run it if you think of it":
   the manuscript does not go to DOCX until this exits 0.

   ```bash
   python3 <this skill's folder>/scripts/check_ai_patterns.py --manuscript manuscript.md \
       --strict --out qc/no_ai_trace.json
   ```

   Exit 1 means at least one Major (prose em-dash, banned vocabulary, § marker, AI-disclosure
   in the body). Fix the text and re-run, do not lower a threshold and do not skip the gate.
   Minor findings (italic density, hedging density, eligibility prose) print for judgement and
   do not block. The canonical rule is `references/anti-ai-rules.md`; the banned-vocabulary
   list is the `BANNED_VOCAB` constant inside the script, and that is the only place it lives.

   `/humanize` stays available for rewriting flagged passages, but it is the fix, not the gate.

Surface, once and neutrally: journal AI-use policies vary (ICMJE asks for disclosure of AI
assistance in writing). Whether to disclose is the user's decision. Do not lecture; do not
re-ask.

---

## House Style (frozen)

- **Draft format (classic submission):** Times New Roman 12 pt, double spacing, 2.5 cm margins,
  **justified body**, **each major section on a new page** (page-break-before on section
  headings), TNR bold headings. **Line numbers ON by default** (continuous, at the side, as journals
  require for peer review); toggle them off only for a clean reading copy. This is the
  working/revision format. After co-author revision is complete, **manuscript matching**
  re-formats to the target journal's profile. See `references/docx-clean-build.md`.
- **Title page (first page):** centered bold title (TNR 16), centered italic authors
  (TNR 12) with superscript affiliation marks, centered affiliations, then a left-aligned,
  **mandatory** "Corresponding author:" block on separate lines (label / name / department and
  hospital / university, postcode city, country / email), single-spaced; Abstract on the next page.
  The corresponding-author block is required in every manuscript; carry it in the markdown under
  `## Authors`. See `references/style-reference.md` and `references/docx-clean-build.md`.
- **Affiliation disputes are resolved against published evidence, not against the comment.** When
  co-authors who appear on several papers from the same group send contradictory corrections about
  their own affiliations, do not edit the title page from the literal reading of one comment. Take a
  paper already published with the same author group as the reference, confirm it on a second
  published paper via PubMed, and only then apply the change.
- **Abbreviations lists (MANDATORY, two places):** (1) at the **end of the Abstract**, a list of the
  abbreviations used in the abstract; (2) at the **end of the article** (in Declarations, as "List of
  abbreviations"), a list of every abbreviation used in the main text. Each entry is the abbreviation
  followed by its expansion, comma-separated (e.g. "AKI, acute kidney injury; FEUrea, fractional
  excretion of urea"). This is separate from the per-table/per-figure abbreviation line. Never omit
  either list; build them from the terms actually used in each scope.
- **Tables (Critical Care default):** editable Word table objects, **no colour or shading**; **full
  gridlines** (all outer + inner borders, single 0.5 pt black, the standard clinical-journal style) kept **through the final draft**, then journal-adapted at manuscript matching (the
  earlier "three-line for final" step is dropped). Any **added table clones the existing analogous
  table's style** (borders, header **bold**, widths), never Word's "Normal Table". Table **title
  bold above** the table; **legend italic below**. A descriptive table that compares groups carries
  a **p-value column** (the Critical Care convention, "< 0.001" for small p), not asterisks;
  model/analytical tables keep the estimate with 95% CI and an exact p-column. The legend ends with
  abbreviations as an italic line (each abbreviation followed by its expansion, comma-separated, no
  "Abbreviations:" label). See `references/tables-figures-house-style.md`.
- **Outcomes are never in the initial descriptive table (Table 1).** Table 1 carries baseline
  demographics, severity, comorbidities and exposure variables only; every outcome (mortality,
  length of stay, complications, recurrence) goes in a **dedicated outcomes table**.
- **Numbers: one decimal, identical everywhere.** Percentages to 1 decimal, OR/HR/sHR to 2, p to 3;
  the **same value in prose, tables, abstract and supplementary**, never round a percentage to a
  whole number in the prose. One composite-unit notation everywhere (`µg/kg·min`, middle dot; never
  the asterisk). See `references/statistical-conventions.md`.
- **Figures (Critical Care default):** referenced as **"Fig. N"**; Wong colorblind-safe palette
  with a fixed group→color mapping, sans-serif labels, ≥600 DPI line art (vector preferred). The
  legend lives in the manuscript text: a descriptive title sentence, what each mark means, the
  test/model and its result, panel labels a/b/c, abbreviations inline. Standard figure set per
  study type. No title or text annotation on the image (axes, data keys, lowercase panel letter
  a/b only); the legend sits below it, with "Fig. N" in bold.
- **Apply the whole house style from the FIRST build (partial styling forces repeated correction rounds).** Pandoc plus a reference template does not produce it. `scripts/apply_house_style.py`
  (called by `build_docx.sh`) does full-bordered tables, line numbers and section page breaks; the
  title page stays paper-specific (needs the author list) and is built in python-docx, because
  pandoc renders the title as a Heading. In the markdown, main sections are `#` (not `##`) and the
  title is removed from the body. Gotcha: pandoc tables use the `Table` style and `Compact`
  paragraph style; if the reference template lacks them the columns collapse (each cell stacks).
  `house_style_template.docx` defines both. `<w:tblW>` goes AFTER `<w:tblStyle>` in `tblPr`
  (CT_TblPr order) or Word reports unreadable content. Read both references before building.
- **The manuscript is the clean final protocol, never the work diary.** Methods,
  Results and the flow diagram describe the study as finally defined, not the sequence of passes,
  audits, re-extractions, reinstatements or rule changes that produced it. Concretely: (1) the
  PRISMA/STROBE/CONSORT diagram carries only the standard nodes (identified → duplicates removed →
  screened → sought → not retrieved → assessed → excluded with merged reasons → included); every
  exclusion decided after the full text was read, at whatever internal stage (full-text screening,
  extraction re-confirmation, later audits), is one "reports excluded" block with reasons merged by
  category, and unreachable full texts go under "not retrieved", never under "excluded". (2) An
  inclusion/exclusion criterion that was tightened or added during the work is written as a primary
  eligibility criterion of the analysis from the start, with no "protocol amendment", date or
  "post hoc" label, unless the user explicitly asks to declare it; the internal `PROTOCOL.md` keeps the
  dated amendment log, and the registration (PROSPERO etc.) must be filed or updated to match the
  final criteria so that the manuscript and the registered protocol agree. (3) Only an *analysis*
  that the user has decided to present as post hoc (an added comparison, an unplanned model) is
  labelled post hoc, and that is discussed with the user first; default is not to label. (4) Internal QC
  events (a recheck that changed k, a selection rule that replaced an earlier heuristic, agents,
  batches, "earlier versions of this synthesis") never appear in the paper; the current method is
  described once, in the present tense of the final analysis. The RESUME/DRAFT_STATUS notes are the
  place for the diary.
- **No horizontal-rule separators.** Never author `---` / `***` between sections in the manuscript
  markdown; headings delimit sections. A horizontal rule renders as a literal "---" line in Word.
  The builder strips them, but keep them out of the source.

---

## Skill Integration Map

| Phase | Skills (use if installed) |
|---|---|
| 0 Setup | `/design-study`, `/check-reporting` |
| 1 SAP | `/clean-data`, `/deidentify`, `/search-lit`, `/define-variables`, `/calc-sample-size`, `/design-study` |
| 2 Analysis | `/analyze-stats`, `/make-figures` |
| 4-7 Drafting | section guides, `/search-lit`, `/humanize`, `/academic-aio` (optional) |
| 8 QC | `/check-reporting`, `/verify-refs`, `/self-review`, `/peer-review`, `/manage-refs`, `/humanize` |

Before spawning any subagent via the Agent tool, choose the model by task: `haiku` for file
ops/grep/transforms, `sonnet` for writing/analysis/reasoning, `opus` only for tasks that failed
on sonnet or are high-stakes.

---

## Output Contract

| Artifact | Path |
|---|---|
| Frozen SAP | `00_SAP.md` |
| Analysis tables (source of truth) | `02_analysis/tables/*.csv` |
| Figures + manifest | `02_analysis/figures/` |
| Reference library (RIS) | `03_refs/references.ris` |
| Working draft | `manuscript.md` |
| Reporting checklist | `qc/reporting_checklist.md` |
| Clean submission DOCX | `submission/<paper>_final.docx` |

## Anti-Hallucination

- Never fabricate a reference, a citekey, a p-value, an OR/HR, or an N. Every number traces to a
  CSV cell; every reference is verified against PubMed/CrossRef.
- Never claim an analysis ran without the script and its CSV output existing.
- Never report a journal requirement from memory; load the profile or ask.
- If a result undercuts the headline, report it. Do not drop disk-present analyses from the paper.
