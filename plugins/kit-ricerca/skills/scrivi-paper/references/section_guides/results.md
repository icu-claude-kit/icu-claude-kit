# Results: section guide

How to draft the Results section. Loaded at Phases 4-7 after Methods. Results reports what the
analysis produced. Nothing else.

Honor the sibling conventions, do not restate them:
- Voice (first person plural), past tense, banned vocabulary/structures: `references/anti-ai-rules.md`.
- Number formats and the models that generate them: `references/statistical-conventions.md`.
- Table/figure house style and the standard figure set: `references/tables-figures-house-style.md`.
- The active reporting map (STROBE / CONSORT / PRISMA): `references/study_types/*.md`.

## Hard rule: facts only

Results states facts. No interpretation, no comparison to prior literature, no causal language.

- **Every number is backed by a CSV cell** in `02_analysis/tables/*.csv`. Numbers are never
  hand-typed in prose; they are read from the table that the analysis wrote
  (`references/statistical-conventions.md`).
- **No interpretation.** Do not explain why a result is what it is, do not say what it means, do
  not call it expected or surprising. Interpretation lives in the Discussion.
- **No literature.** No "consistent with previous reports", no citations to other studies' numbers.
- **No causal language.** Association language only: "X was associated with higher mortality
  (OR …)". Never "caused", "led to", "resulted in", "due to", "because of", "drove". An
  observational design buys association, not cause.

## Structure (fixed order)

1. **Study population and flow.** The screening-to-analysis numbers (screened → excluded by
   criterion → analysed), matching the flow diagram (STROBE / CONSORT / PRISMA per
   `references/tables-figures-house-style.md`). Then the baseline description, pointing to Table 1.
   Report Table 1 between-group differences per the p-value-column policy in
   `references/statistical-conventions.md` (Critical Care default; SMD column only for
   propensity-score analyses); do not re-test in prose what the table already shows.
2. **Primary endpoint.** The pre-specified primary analysis and its estimate with CI, in the
   format fixed by `references/statistical-conventions.md` (OR [95% CI] / HR, 95% CI / β [95% CI] /
   AUROC [95% CI]). One result, stated plainly.
3. **Secondary endpoints.** Each pre-specified secondary analysis, same number discipline.
4. **Subgroup and sensitivity analyses.** Every subgroup and sensitivity analysis the Methods
   promised, reported even when it undercuts the headline. A promised-but-absent analysis is a
   HALT (`references/statistical-conventions.md`). Label any post-hoc analysis as post-hoc.

## Mirror-symmetry rule (text ↔ tables ↔ figures)

The text and the display items must be a mirror of each other.
- **Every table and figure is cited at least once** in the text, in order (Table 1 before Table 2,
  Figure 1 before Figure 2).
- **Every number in the text equals the table cell** it comes from, to the same decimals
  (`references/statistical-conventions.md`: % to 1, OR/HR/SMD to 2, p to 3 or "< 0.001").
- The text does not introduce a number that lives in no table, and no table row goes unmentioned.
  A mismatch here is a P0 numeric defect, on par with a direction reversal.

## Missing data

Report what was missing and how it was handled, factually (STROBE 12c). State the missingness rate
per key variable and the analysis set actually used (complete cases vs imputed), consistent with
the strategy the Methods promised and the thresholds in `references/statistical-conventions.md`.
No interpretation of why data were missing.

## Incremental-value claims

An incremental-value claim ("adding X improved discrimination") must report the **nested-model
comparison**, not a standalone number. State the base model, the model with X added, and the
change metric with its CI: **ΔAUC**, **NRI**, or **IDI**. "The model with X had AUC 0.78" alone is
not an incremental-value result; report 0.78 vs 0.72 and the ΔAUC [95% CI] (and its p where the
SAP specified one). The comparison must have been named in the Methods Statistical Analysis
subsection (`references/section_guides/methods.md`).

## Anti-interpretation self-check (run on every paragraph)

Answer no to all five, or rewrite:
1. Does the sentence explain **why** the result occurred?
2. Does it **cite a study** or compare to prior literature?
3. Does it say **"suggests" / "implies" / "indicates" / "may reflect"**?
4. Does it use an **evaluative adjective without a number** ("a strong association", "a marked
   increase", "a notable difference") instead of the value?
5. Does it use **"interestingly" / "notably" / "strikingly" / "as expected"**?

Any yes belongs in the Discussion. Move it there or cut it. When the interpretation is worth
keeping, cut it from Results and **pick it up in the Discussion** (do not simply delete a real point).
A deterministic reminder runs at build: `scripts/lint_results.py` flags interpretive markers
(indicat*/suggest*/implies/"may reflect"/"consistent with"/because/due to/closing "-ing") in the
Results section, WARN only, non-blocking, for a human to move or confirm.

## Results-specific anti-AI patterns

Per `references/anti-ai-rules.md`, Results fails most on these:
- **Closing -ing analysis**: "…, suggesting a protective effect" / "…, highlighting the role of
  X." End the sentence at the fact; the interpretation moves to the Discussion.
- **Evaluative adjective without a number**: replace "substantially higher" with the value and CI.
- **Hedging-as-interpretation**: "this may indicate…" is interpretation wearing a hedge; remove it.
- Plus the manuscript-wide bans (em dash, rule of three, banned vocabulary, copula avoidance) from
  `references/anti-ai-rules.md`.

## Writer → critic → fixer loop

1. **Writer.** Draft the four blocks pulling every number from `02_analysis/tables/*.csv`.
   Citations are not used in Results.
2. **Critic.** Score /100. Deductions: any number not traceable to a CSV cell; any
   interpretation / literature / causal verb; a mirror-symmetry break (uncited display item or
   text/table number mismatch); a promised analysis missing; an incremental-value claim without
   its nested-model comparison; a failed anti-interpretation self-check item; Results anti-AI
   patterns above threshold.
3. **Fixer.** Apply the line-level feedback.
4. Loop until the score is **≥ 85/100**, **max 3 rounds**. Then run the anti-AI pass
   (`references/anti-ai-rules.md`) and `/humanize` to < 2.0 patterns / 1000 words.
