# Methods: section guide

How to draft the Methods section of an IMRaD manuscript in English. Loaded at Phases 4-7 when
the user asks to write Methods. Methods is written first because Results, Discussion, Abstract
and Introduction all depend on it.

Honor the sibling conventions, do not restate them:
- Voice, tense, banned vocabulary/structures: `references/anti-ai-rules.md`.
- Number formats, models-by-outcome, missing-data thresholds, Table 1 policy:
  `references/statistical-conventions.md`.
- Table/figure house style: `references/tables-figures-house-style.md`.
- Prose backbone (default): `references/style-reference.md`.
- The active reporting map (STROBE / CONSORT / PRISMA): `references/study_types/*.md`, selected
  at Phase 0. Keep that file open while drafting; Methods is where most of its items are answered.

## Frame the section with PICO before writing a word

State PICO to yourself first, then let it drive the paragraph order:
- **P**opulation, who, where, when (the Participants paragraph).
- **I**ntervention / exposure, the thing whose effect you study (Variables: exposure).
- **C**omparator, the reference group or dose level (Variables: exposure levels / arms).
- **O**utcome, primary and secondary endpoints (Variables: outcomes).

PICO maps one-to-one onto the paragraphs below. If a PICO element has no home in the draft, a
paragraph is missing.

## Paragraph-by-paragraph order (fixed)

Follow the default backbone (`references/style-reference.md`) for structure and prose.
Past tense, first person plural, active voice throughout.

1. **Study Design and Setting.** One paragraph. Name the design (retrospective single-centre
   cohort / prospective observational / RCT / systematic review), the unit (ICU, hospital,
   city), the calendar window (e.g. 2016-2022), and the source population. Cross-reference the
   active reporting map: STROBE items 4-5 / CONSORT 3 / PRISMA registration here.

2. **Participants.** Inclusion and exclusion criteria as lettered lists. Inclusion first, then
   exclusion:

   > Patients were eligible if they met all of the following: a) age ≥ 18 years; b) ICU admission
   > with septic shock (Sepsis-3); c) at least one recorded norepinephrine infusion.
   > We excluded patients with a) … ; b) … ; c) … .

   Give the screening source (EHR query, registry) and how eligibility was checked. This paragraph
   answers STROBE 6 / CONSORT 3b / PRISMA eligibility.

3. **Variables, exposure, outcome, covariates, data sources.** Define every variable that will
   appear in any table. For each: the operational definition, the cutoff and its citation (from
   `/define-variables`, never an ad-hoc phenotype), the unit, and the data source/measurement
   method. Order: exposure → primary outcome → secondary outcomes → covariates. State central
   tendency once (median [IQR] or mean (SD)) per `references/statistical-conventions.md`; do not
   re-decide it later. STROBE 7-8 / CONSORT 6.

4. **Bias.** A short, explicit paragraph (STROBE 9). Name the sources of bias you anticipated
   (selection, indication, immortal-time, measurement) and the design step that addresses each.
   This is not the Limitations section: here you state the prevention, not the residual.

5. **Study size.** How N was arrived at (STROBE 10 / CONSORT 7a). For a fixed cohort, the
   available sample over the window. For a powered design, the sample-size calculation from
   `/calc-sample-size`: assumed effect, alpha, power, resulting N.

6. **Statistical Analysis.** The promise ledger of the paper (detailed below).

7. **Ethics.** Protocol number, committee, and consent model (detailed below).

## Statistical Analysis subsection: promised-analysis completeness

This subsection is a contract. **Every analysis that appears in Results must be named here, and
nothing in Results may appear that was not pre-specified here** (or is explicitly labelled
post-hoc). The frozen `00_SAP.md` is the source; this paragraph is its prose rendering.

Name, in order:
- The descriptive scheme and the central-tendency format (one, per
  `references/statistical-conventions.md`).
- The primary model, chosen by outcome type from the models-by-outcome table in
  `references/statistical-conventions.md` (logistic → OR; Cox → HR + PH check; linear → β;
  AUROC for discrimination; mixed-effects for repeated measures).
- The covariates and the selection criterion.
- The missing-data strategy and the named assumption (MCAR/MAR), per the thresholds in
  `references/statistical-conventions.md` (< 10% complete-case stated; ≥ 10% multiple imputation
  with the imputation model described).
- Every sensitivity and subgroup analysis the SAP promised.
- For any incremental-value claim, the nested-model comparison that backs it (ΔAUC / NRI / IDI),
  not a standalone metric.
- The significance threshold, the software, and the version.

Before finishing, run the completeness cross-check: list the planned tables and figures from the
SAP, and confirm each has a sentence in this subsection that produces it. A table with no method
named, or a method named with no table, is a defect. A promised-but-absent analysis is a HALT
(per `references/statistical-conventions.md`).

## Ethics paragraph

- Protocol/approval number and the approving committee (e.g. the local ethics committee
  reference). Never fabricate a number; if absent, insert a bracketed placeholder for the user.
- Consent model by design: retrospective → state the **waiver of informed consent** the committee
  granted and the basis (anonymized routine-care data). Prospective / RCT → state the **written
  informed consent** obtained from participants or surrogates, plus trial registration (ISRCTN /
  ClinicalTrials.gov ID) for an RCT.
- Declaration of Helsinki compliance.
- **AI/LLM writing disclosure is OFF by default** (No-AI-Trace Gate in SKILL.md). Do not add an
  AI-assistance sentence to Methods or Ethics unless the user turns disclosure on for a journal
  that requires it.

## Methods-specific anti-AI patterns (hit these first)

Per the per-section table in `references/anti-ai-rules.md`, Methods fails most on **filler
phrases** and **passive voice**.

- Filler openers: "In order to assess…" → "To assess…"; "It is important to note that all
  patients…" → "All patients…"; "Due to the fact that…" → "Because…". Delete and state the action.
- Passive voice: "Data were collected by the investigators" → "We collected data from the EHR."
  Keep the actor. The one defensible passive is a standard assay where the operator is irrelevant
  ("Lactate was measured on a …"), and even there prefer naming the method.
- Copula avoidance ("the primary endpoint was defined as / served as") → "The primary endpoint was
  ICU mortality."
- No em dash, no forced rule of three, no banned vocabulary (`references/anti-ai-rules.md`).

## Writer → critic → fixer loop

1. **Writer.** Draft the seven paragraphs from `00_SAP.md`, the outline, and the active reporting
   map. Citations are `[N]` placeholders tied to `03_refs/references.ris`; never invent a string.
2. **Critic.** Score /100. Deductions: any reporting-map item unanswered; a Statistical Analysis
   subsection that fails the promised-analysis cross-check; inclusion/exclusion not lettered;
   central tendency undeclared or inconsistent; missing-data threshold not applied; missing
   protocol number / consent model; Methods anti-AI patterns above threshold.
3. **Fixer.** Apply the line-level feedback.
4. Loop until the score is **≥ 85/100**, **max 3 rounds**. Then run the anti-AI pass
   (`references/anti-ai-rules.md`) and `/humanize` to < 2.0 patterns / 1000 words.
