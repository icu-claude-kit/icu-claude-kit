# STROBE: Retrospective Observational Study

Reporting map and section model for a retrospective cohort or case-control study in ICU /
critical-care research. Guideline: STROBE (von Elm E et al., Lancet 2007;370:1453-1457).

Conventions defined elsewhere, referenced here:
- Statistical formats and the Table 1 policy: `references/statistical-conventions.md`
  (Critical Care default: observational Table 1 = Overall + groups + a **p-value column** when
  groups are compared, no asterisks; SMD column only for propensity-score analyses).
- Anti-AI prose rules: `references/anti-ai-rules.md`.
- Tables / figures house style: `references/tables-figures-house-style.md`.
- Voice: first person plural; past tense in Methods/Results, present in Background/Discussion/
  Conclusions; active voice.

State once in Methods (Study Design subsection):
> "The study was reported in accordance with the Strengthening the Reporting of Observational
> Studies in Epidemiology (STROBE) guidelines."

The study type ("retrospective cohort study" / "retrospective case-control study") must appear in
the title or the abstract (item 1a), not only in Methods.

---

## STROBE 22-item map → manuscript section

| Item | STROBE topic | Section | Required content |
|---|---|---|---|
| 1a | Title | Title | Study design in the title or abstract ("retrospective cohort study") |
| 1b | Abstract | Abstract | Informative, balanced structured abstract; numbers match the body |
| 2 | Background/rationale | Background §1-3 | Scientific background and rationale for the study |
| 3 | Objectives | Background §last | Specific objectives and any pre-specified hypotheses |
| 4 | Study design | Methods: Study Design | Key design elements early in the paper (retrospective cohort vs case-control) |
| 5 | Setting | Methods: Study Design | Institution, city, country, calendar dates, clinical context; period of recruitment, exposure, follow-up |
| 6 | Participants | Methods: Participants | (cohort) eligibility criteria, sources, selection method, follow-up; (case-control) case/control definitions, matching criteria, controls per case |
| 7 | Variables | Methods: Variables | Operational definitions of outcomes, exposures, predictors, confounders, effect modifiers |
| 8 | Data sources / measurement | Methods: Variables | Source and measurement method for each variable; comparability of methods across groups |
| 9 | Bias | Methods: Bias | Potential sources of bias and the steps taken to address them |
| 10 | Study size | Methods: Study size | How study size was arrived at (a priori calculation or explicit exploratory justification) |
| 11 | Quantitative variables | Methods: Statistical Analysis | How continuous variables were handled; groupings and rationale |
| 12 | Statistical methods | Methods: Statistical Analysis | All methods, subgroups/interactions, missing-data handling, loss-to-follow-up handling, sensitivity analyses |
| 13 | Participants (flow) | Results: Study Population | N at each stage (eligible, examined, included, analysed); reasons for exclusion; flow diagram |
| 14 | Descriptive data | Results: Study Population | Participant characteristics, missing per variable, follow-up time/exposure summary |
| 15 | Outcome data | Results: Primary Outcome | Event counts or summary measures over time (cohort); exposure counts (case-control) |
| 16 | Main results | Results: Primary Outcome | Unadjusted and confounder-adjusted estimates with 95% CI; confounders adjusted for and why |
| 17 | Other analyses | Results: Secondary Outcomes | Subgroups, interactions, sensitivity analyses |
| 18 | Key results | Discussion §1 | Summarise key results with reference to study objectives |
| 19 | Limitations | Discussion: Limitations (separate subsection) | Each bias by source, direction, and likely magnitude; strengths in closing |
| 20 | Interpretation | Discussion §body | Cautious interpretation given objectives, limitations, similar studies |
| 21 | Generalisability | Discussion §body | External validity; local practice vs other centres |
| 22 | Funding | Declarations | Funding source and the funder's role; role of any data sources |

---

## Methods structure (fixed subsection order)

Heading uppercase; subsections in Title Case. Past tense, first person plural.

1. **Study Design** (items 4, 5), Retrospective cohort vs case-control, stated explicitly.
   Single- or multi-centre; institution, city, country. Recruitment period as
   "between [month year] and [month year]". Ethics: protocol number, institution, and the
   **retrospective consent waiver** (the institutional review board waived informed consent given
   the retrospective design). The STROBE sentence above.
2. **Participants** (item 6), Inclusion criteria a) b) c)…; exclusion criteria a) b) c)…
   Selection method: consecutive vs random sampling (consecutive inclusion is a strength against
   selection bias, state it). Follow-up window, ascertainment method, censoring definition for
   time-to-event analyses. Case-control: case and control definitions, matching, controls per case.
3. **Variables** (items 7, 8), Primary exposure: operational definition, units, how captured.
   Primary and secondary outcomes: operational definition and source (EHR field, ICD code, lab
   value, report). Covariates and confounders with definitions. Data source per variable.
4. **Bias** (item 9), Name the relevant biases (selection, information, confounding) and the
   mitigation for each (consecutive inclusion, standardized EHR extraction, multivariable
   adjustment, sensitivity analyses). This subsection foreshadows Limitations; keep them consistent.
5. **Study size** (item 10), A priori sample-size calculation with assumptions, OR an explicit
   statement that the study was exploratory and used all eligible patients in the period (the usual
   retrospective case). Do not invent a power calculation post hoc.
6. **Statistical Analysis** (items 11, 12), Software and version. Continuous and categorical
   formats, tests, and the multivariable model per `references/statistical-conventions.md`.
   Missing-data strategy (rate per variable; < 10% complete-case, ≥ 10% multiple imputation), the
   missingness assumption, significance threshold (p < 0.05, two-tailed), and any pre-specified
   sensitivity analyses. Table 1 follows the observational policy (Overall + groups + a p-value
   column when groups are compared, Critical Care default; SMD column only for propensity-score
   analyses).

---

## Results structure (fixed subsection order)

Heading uppercase; subsections in Title Case. Past tense, facts only, every number traced to a
`02_analysis/tables/*.csv` cell. No interpretation, no literature, no causal language here.

1. **Study Population / flow** (items 13, 14), Flow sentence: "Between [date] and [date], [N]
   patients were screened; [N] were excluded ([reasons]); [N] were included in the final analysis
   (Figure 1)." Then baseline characteristics by the grouping in the SAP (Table 1), missing per
   variable, and follow-up time.
2. **Exposure description**, Distribution of the primary exposure: doses, timing, levels/tertiles
   as defined in the SAP. One short paragraph; no outcome inference yet.
3. **Primary Outcome** (items 15, 16), Unadjusted result (n (%) or median [IQR]) and the
   between-group comparison; then the adjusted estimate, OR [95% CI] or HR [95% CI] with its p,
   naming the confounders adjusted for. For discrimination report AUROC [95% CI], optimal
   threshold, sensitivity, specificity.
4. **Secondary Outcomes** (item 17), One paragraph per secondary outcome:
   "[Outcome] occurred in [n] patients ([%]); [association] with [exposure] (HR/OR [CI]; p = [v])."
   Report every pre-specified sensitivity analysis, including any that undercuts the primary finding.

---

## Limitations (Discussion subsection, item 19)

Separate subsection after the interpretive paragraphs. Open with: "This study has several
limitations." For each item, one sentence naming the bias and one stating its **direction** and
**likely magnitude**. Cover the standard retrospective single-centre set, adapted to the paper:

1. **Retrospective design / residual confounding**, randomization was not possible and
   unmeasured confounders remain. Direction uncertain; magnitude potentially large for any causal
   reading, so estimates are associational.
   > "The retrospective design precluded randomization, and residual confounding from unmeasured
   > variables cannot be excluded; the reported associations should not be read as causal."

2. **Single-centre generalisability**, local protocols (dose thresholds, weaning rules,
   admission policy) shape the result. Direction: narrows external validity rather than biasing the
   internal estimate; magnitude depends on how far other units' practice diverges.
   > "Our findings reflect practice at a single tertiary centre and may not generalise to units
   > with different vasopressor or weaning protocols."

3. **Missing data**, give the rate for key variables and the strategy. Direction depends on the
   mechanism; under MNAR a complete-case analysis can bias in either direction, magnitude scaling
   with the missingness rate.
   > "Missing data for [variable] ([N]%) were handled with [method]; this may bias estimates if
   > data were not missing at random, with the effect growing as missingness increases."

4. **Confounding by indication**, sicker patients receive more of the exposure, inflating the
   apparent harm. Direction: biases the exposure-outcome estimate **away from the null** (toward
   harm); magnitude often material despite severity adjustment.
   > "Confounding by indication is inherent: patients receiving higher [exposure] doses were more
   > severely ill at baseline, so residual severity may inflate the association toward harm despite
   > adjustment for [scores]."

5. **WLST informative censoring** (if applicable), withdrawal of life-sustaining treatment is
   tied to prognosis and may differ by group. Direction: in time-to-event analyses it
   underestimates mortality in the sicker group (informative censoring); magnitude depends on how
   often WLST drives the outcome.
   > "Withdrawal of life-sustaining treatment decisions were not uniformly recorded and may
   > introduce informative censoring, underestimating mortality in the more severely ill group."

6. **Information bias from the EHR**, values come from routine documentation, not protocolised
   measurement. Direction: usually non-differential misclassification, **attenuating** associations
   toward the null; magnitude modest but real.
   > "Data were extracted from electronic health records; documentation gaps may misclassify
   > exposure or covariates non-differentially, attenuating the observed associations toward the
   > null."

Close with strengths (required for the item 19 balance):
> "Despite these limitations, strengths include consecutive inclusion, the sample size, granular
> per-patient data, and complete follow-up."
