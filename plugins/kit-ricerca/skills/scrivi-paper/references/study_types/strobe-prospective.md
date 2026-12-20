# STROBE: Prospective Observational Study

Reporting map and section model for a prospective observational cohort (or nested case-control) in
ICU / critical-care research. Guideline: STROBE (von Elm E et al., Lancet 2007;370:1453-1457). Same
22 items as the retrospective map; this file marks what differs for a prospective design.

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

The study type ("prospective observational cohort study") must appear in the title or the abstract
(item 1a).

---

## What differs from a retrospective study

A prospective design changes five things; carry them into Methods, the ethics statement, and
Limitations.

1. **A priori protocol and registration**, the protocol, endpoints, and analysis plan were fixed
   before data collection. Register the study (ClinicalTrials.gov or equivalent) and report the
   registration number; the frozen SAP predates enrolment. This is a stronger defence against
   HARKing than a retrospective SAP and should be stated as such.
2. **Prospective standardized data collection**, variables were captured on a pre-designed case
   report form with defined timing and definitions, so information and recall bias are lower than in
   an EHR-extracted retrospective cohort. Describe the CRF, the measurement schedule, and inter-rater
   procedures if relevant.
3. **Pre-defined follow-up and censoring**, the follow-up window, visit schedule, and censoring
   rules were set in advance. Report planned versus achieved follow-up and the reasons for any
   loss, which is now a primary reporting obligation (item 14).
4. **Pre-specified sample size**, a power calculation usually drives enrolment. Report the target
   N, the assumptions (effect size, alpha, power, expected event rate), and whether enrolment met it.
5. **Prospective informed consent**, participants (or surrogates, common in ICU) gave informed
   consent before enrolment. Report the consent process and any deferred/surrogate-consent
   provision. This replaces the retrospective consent waiver; do not use waiver language.

---

## STROBE 22-item map → manuscript section

| Item | STROBE topic | Section | Required content (prospective specifics in bold) |
|---|---|---|---|
| 1a | Title | Title | Study design in title or abstract ("prospective observational cohort study") |
| 1b | Abstract | Abstract | Informative, balanced structured abstract; numbers match the body |
| 2 | Background/rationale | Background §1-3 | Scientific background and rationale |
| 3 | Objectives | Background §last | Specific objectives and **pre-registered hypotheses** |
| 4 | Study design | Methods: Study Design | Prospective observational cohort; **registration number; protocol predates enrolment** |
| 5 | Setting | Methods: Study Design | Institution(s), city, country, dates; **enrolment, exposure, and follow-up periods** |
| 6 | Participants | Methods: Participants | Eligibility, sources, selection; **planned follow-up schedule and censoring rules** |
| 7 | Variables | Methods: Variables | Operational definitions of outcomes, exposures, confounders, effect modifiers |
| 8 | Data sources / measurement | Methods: Variables | **Pre-designed CRF, measurement timing, standardized instruments; inter-rater procedures** |
| 9 | Bias | Methods: Bias | Sources of bias and mitigation; **standardized prospective collection reduces information/recall bias** |
| 10 | Study size | Methods: Study size | **A priori power calculation with assumptions; target vs achieved enrolment** |
| 11 | Quantitative variables | Methods: Statistical Analysis | How continuous variables were handled |
| 12 | Statistical methods | Methods: Statistical Analysis | All methods, subgroups/interactions, missing data, **loss-to-follow-up handling**, sensitivity analyses |
| 13 | Participants (flow) | Results: Study Population | N at each stage; **numbers consented, enrolled, completing follow-up, lost**; flow diagram |
| 14 | Descriptive data | Results: Study Population | Characteristics, missing per variable, **follow-up time and completeness** |
| 15 | Outcome data | Results: Primary Outcome | Event counts or summary measures over the follow-up period |
| 16 | Main results | Results: Primary Outcome | Unadjusted and adjusted estimates with 95% CI; confounders adjusted for |
| 17 | Other analyses | Results: Secondary Outcomes | Subgroups, interactions, **pre-specified** sensitivity analyses |
| 18 | Key results | Discussion §1 | Key results with reference to objectives |
| 19 | Limitations | Discussion: Limitations (separate subsection) | Each bias by source, direction, likely magnitude; strengths in closing |
| 20 | Interpretation | Discussion §body | Cautious interpretation given objectives, limitations, similar studies |
| 21 | Generalisability | Discussion §body | External validity; enrolling-centre case-mix vs other settings |
| 22 | Funding | Declarations | Funding source and the funder's role |

---

## Methods structure (fixed subsection order)

Heading uppercase; subsections in Title Case. Past tense, first person plural.

1. **Study Design** (items 4, 5), Prospective observational cohort, single- or multi-centre;
   institution, city, country. Enrolment period as "between [month year] and [month year]".
   **Registration number and registry**; the protocol and SAP were fixed before enrolment. Ethics:
   protocol number, institution, and **prospective informed consent** (or surrogate/deferred
   consent in the ICU). The STROBE sentence above.
2. **Participants** (item 6), Inclusion a) b) c)…; exclusion a) b) c)… Selection method.
   **Planned follow-up schedule, visit windows, and censoring rules set a priori.**
3. **Variables** (items 7, 8), Primary exposure and outcomes with operational definitions and
   units. **Pre-designed CRF, the timing of each measurement, standardized instruments, and
   inter-rater procedures where applicable.**
4. **Bias** (item 9), Name selection, information, and confounding bias and the mitigation for
   each. State that prospective standardized collection lowers information and recall bias relative
   to a retrospective EHR cohort. Keep consistent with Limitations.
5. **Study size** (item 10), **A priori power calculation**: assumptions (expected effect size,
   alpha, power, event rate), the target N, and whether enrolment met it. If enrolment fell short,
   say so and address the impact on precision.
6. **Statistical Analysis** (items 11, 12), Software and version. Formats, tests, and the
   multivariable model per `references/statistical-conventions.md`. **Loss-to-follow-up handling**
   and the missing-data strategy (rate per variable; < 10% complete-case, ≥ 10% multiple
   imputation), missingness assumption, threshold (p < 0.05, two-tailed), pre-specified sensitivity
   analyses. Table 1 follows the observational policy (Overall + groups + a p-value column when
   groups are compared, Critical Care default; SMD column only for propensity-score analyses).

---

## Results structure (fixed subsection order)

Heading uppercase; subsections in Title Case. Past tense, facts only, every number traced to a
`02_analysis/tables/*.csv` cell. No interpretation, no literature, no causal language here.

1. **Study Population / flow** (items 13, 14), Flow sentence covering screened, **consented,
   enrolled, completing follow-up, and lost to follow-up**: "Between [date] and [date], [N] patients
   were screened; [N] consented; [N] were enrolled; [N] completed follow-up ([N] lost) (Figure 1)."
   Baseline characteristics by the SAP grouping (Table 1), missing per variable, and follow-up
   completeness.
2. **Exposure description**, Distribution of the primary exposure over the follow-up period.
3. **Primary Outcome** (items 15, 16), Unadjusted result and between-group comparison; then the
   adjusted estimate, OR [95% CI] or HR [95% CI] with its p, naming the confounders. For
   discrimination report AUROC [95% CI], threshold, sensitivity, specificity.
4. **Secondary Outcomes** (item 17), One paragraph per secondary outcome; report every
   pre-specified sensitivity analysis, including any that undercuts the primary finding.

---

## Limitations (Discussion subsection, item 19)

Separate subsection after the interpretive paragraphs. Open with: "This study has several
limitations." For each item, one sentence naming the bias and one stating its **direction** and
**likely magnitude**. Residual confounding still applies (observational, not randomized). The
prospective-specific set:

1. **Loss to follow-up**, patients lost may differ systematically from those retained. Direction:
   if loss is related to outcome, it biases the estimate in the direction of the retained group;
   magnitude scales with the loss rate, material above roughly 10-20%.
   > "[N]% of participants were lost to follow-up; if loss was related to outcome, the estimate is
   > biased toward the retained group, with the effect growing as the loss rate rises."

2. **Hawthorne effect**, patients and clinicians knew they were observed and may have changed
   behaviour, so the cohort may not reflect routine care. Direction: usually moves event rates
   toward better-than-usual care, attenuating exposure-outcome associations; magnitude modest but
   hard to quantify.
   > "Awareness of observation may have altered clinician and patient behaviour (Hawthorne effect),
   > shifting care toward protocol and likely attenuating the observed associations."

3. **Residual confounding**, observational design leaves unmeasured confounders despite
   prospective measurement. Direction uncertain; magnitude smaller than in a retrospective cohort
   because key confounders were captured prospectively, but not eliminated.
   > "As an observational study, residual confounding from unmeasured variables cannot be excluded
   > despite prospective, standardized data collection; the associations should not be read as
   > causal."

4. **Generalisability**, the enrolling centre's case-mix, protocols, and consent constraints
   shape the cohort. Direction: narrows external validity rather than biasing the internal
   estimate; magnitude depends on how far other settings diverge. Note any selection introduced by
   the consent requirement (e.g. exclusion of patients unable to consent without a surrogate).
   > "Findings reflect the case-mix and protocols of the enrolling centre(s), and the consent
   > requirement may have excluded the most acutely ill patients, limiting generalisability."

Close with strengths (required for the item 19 balance):
> "Despite these limitations, strengths include the pre-registered protocol, prospective
> standardized data collection, the pre-specified sample size, and complete pre-defined follow-up."
