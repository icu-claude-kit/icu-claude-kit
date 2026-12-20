# Section Guide: Introduction and Abstract

Draft these LAST, after Methods, Results, and Discussion. Both depend on the final numbers: the
Abstract reports them, and the Introduction's aim and hypothesis must match the question the frozen
analysis actually answered. Writing them last keeps the aim, the primary estimand, and every number
consistent with `02_analysis/tables/*.csv`. Voice and tense follow `references/anti-ai-rules.md`
(first person plural; present tense for Background, past for what you did). Style follows
`references/style-reference.md` (default prose style). Number formats follow
`references/statistical-conventions.md`.

---

## Introduction

Three to four paragraphs that tell one story: the gap. The reader should finish knowing why the
question matters, what is unknown, and exactly what you set out to test. Build it as a funnel.

### Paragraph 1: clinical context and burden (with citations)

The condition, its frequency, and why it matters in the ICU. One or two cited facts that establish
scale (incidence, mortality, resource burden). Name the specific number and its source; never
"studies have shown" (`references/anti-ai-rules.md`: vague attribution). Stay in present tense.

- Yes: "Septic shock affects roughly one in three ICU admissions and carries a mortality near 40%
  [N]."
- No: "Sepsis is an important and growing problem worldwide."

### Paragraph 2: what is established

What the field already knows about the exposure or marker, with citations. This sets up the gap by
showing where current knowledge stops. Keep it tight; this is not the Discussion's literature
review.

### Paragraph 3: the knowledge gap

State precisely what is unknown. Not "more research is needed" but the specific unanswered
question: a population not yet studied, a dose range never characterized, a marker never compared
against existing scores, a discrepancy in prior results. The gap must be the thing your analysis
fills, no wider.

- Yes: "Whether peak norepinephrine dose carries prognostic information beyond established severity
  scores in Sepsis-3 septic shock has not been quantified."
- No: "The relationship between vasopressors and outcome remains poorly understood."

### Paragraph 4: aim and hypothesis (mandatory closing form)

End the Introduction with the explicit aim and hypothesis, in this form:

> "The aim of this study was to [test/quantify/compare the specific thing]. We hypothesized that
> [the directional, falsifiable prediction]."

The aim names the primary estimand from the SAP, the same one the Abstract leads with. The
hypothesis is directional and testable, not "we hypothesized there would be a relationship." The aim
must not promise more than the design delivers (the endpoint↔conclusion scope rule in
`references/section_guides/discussion.md` applies here too: a cross-sectional design aims to characterize an
association, not to establish causation).

Do not preview results in the Introduction. The aim states the question; Results answers it.

### Introduction anti-AI patterns (hit first)

Apply `references/anti-ai-rules.md` in full, then these, which cluster in Backgrounds:

- **Significance inflation.** "Devastating", "alarming", "ever-growing burden." Let the cited
  number carry the scale.
- **AI vocabulary.** "Pivotal", "crucial", "shed light on", "pave the way", "landscape." Replace
  with the plain word.
- **Filler openers.** "It is well established that", "In recent years", "It is important to note
  that." Delete and state the fact.
- **Vague attribution.** "Studies have shown", "It has been reported." Cite the specific work:
  "Author et al. [N]."

---

## Abstract

Structured, self-contained, and exact. A reader who sees only the Abstract must understand what you
asked, did, found, and concluded. Every number in it matches the main text and the tables, which
match the CSVs. The Abstract is the most scrutinized prose in the paper (`references/anti-ai-rules.md`
flags it as "all patterns"); scan it twice.

### Format

Inline bold section labels on the same line as the text, not on separate lines (default style,
`references/style-reference.md`):

> **Background** One or two sentences: the gap and the aim. · **Methods** Design, setting, period,
> population, exposure, primary outcome, primary analysis. · **Results** N, then the primary
> estimand with its full statistic, then key secondary findings. · **Conclusions** One sentence of
> interpretation scoped to the endpoint, ending on a clinical implication.

### What leads the Results

Lead with the **pre-specified PRIMARY estimand** from the SAP, with its point estimate and CI
(`references/statistical-conventions.md` formats: OR [95% CI], HR with CI, AUROC [95% CI]). Not the
largest or most impressive effect. Reporting a bigger secondary effect first because it looks better
is **estimand shopping**, and it is a P0 integrity violation: the Abstract must foreground the
question the study was designed to answer, not the result that flatters it. Secondary findings
follow the primary one, each as a clause, not a re-listing of every table row.

Every number traces to a CSV cell and equals the value in Results, the table, and the Discussion
summary. A mismatch across these is a P0 blocker.

### Self-containment

No undefined abbreviations on first use. No "(see Methods)" or "(Table 2)" cross-references; the
Abstract stands alone when pulled into PubMed. No citations in the Abstract.

### Final sentence

A clinical implication, scoped to the endpoint, NOT "further studies are needed." Same rule as the
Discussion conclusion (`references/section_guides/discussion.md`). An observational/cross-sectional Abstract
concludes with an association and its potential use, never a treatment directive.

- Yes: "Peak norepinephrine dose carries prognostic information beyond severity scores and is a
  candidate marker for early risk stratification in septic shock."
- No: "Further research is warranted to confirm these findings."

### Keywords

Five to eight, MeSH-aligned where possible, covering condition, exposure, outcome, population, and
design. Avoid words already in the title (they add no retrieval value).

### Title format

Use the house construction:

> **[association / phenomenon]: a [retrospective / prospective / randomized] [single-centre /
> multi-centre] [cohort study / trial]**

Example: "Norepinephrine dose and ICU mortality in septic shock: a retrospective single-centre
cohort study."

The study type MUST appear in the title or the Abstract (STROBE / CONSORT item 1a: identify the
design with a commonly used term). The house default puts it in the title via the colon-subtitle.
If a target journal bars subtitles, the design term moves to the first sentence of the Abstract
Methods instead, never dropped.

### Abstract anti-AI patterns (hit first)

- **Significance inflation** on the primary result ("striking", "robust" as filler).
- **Estimand shopping** (covered above; leads with the pre-specified primary, full stop on that
  rule).
- **Generic final sentence** ("further studies are needed", "has important implications").
- **Copula avoidance** ("dose serves as a predictor" → "dose is associated with").
- **Rule of three** in Background or Conclusions → two items or one direct sentence.

---

## Writer → critic → fixer loop

Per SKILL.md Phases 4-7, loop up to 3 rounds, then run the anti-AI pass and `/humanize`. Draft the
Introduction first, then the Abstract, so the Abstract Background can mirror the Introduction's gap
and aim.

1. **Writer.** Draft the Introduction funnel and the structured Abstract from the SAP, the final
   Results, and the CSV tables. The aim and the Abstract's lead estimand are the SAME pre-specified
   primary from `00_SAP.md`. Citations stay `[N]` placeholders tied to `03_refs/references.ris`.
2. **Critic.** Score against this checklist, line-level:
   - Introduction: does it funnel context → established → gap → aim, with the gap matching exactly
     what the analysis answered?
   - Does the Introduction close with "The aim of this study was to ... We hypothesized that ..."
     and a directional hypothesis?
   - Abstract: does Results LEAD with the pre-specified primary estimand and its full statistic
     (no estimand shopping)?
   - Does every Abstract number equal the CSV / Results / table value?
   - Is the Abstract self-contained (no cross-refs, no undefined abbreviations, no citations)?
   - Does the final sentence give a scoped clinical implication, not "further studies are needed"?
   - Are there 5-8 keywords, and does the study type appear in the title or Abstract (item 1a)?
   - Anti-AI density < 2.0 / 1000 words; no significance inflation on the primary result?
3. **Fixer.** Revise against the line notes. Re-verify the number trace and the aim↔estimand match
   after each pass. Stop when the checklist is clean or after round 3, then run the anti-AI pass and
   `/humanize` for both sections.
