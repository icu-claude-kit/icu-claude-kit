# CONSORT 2010: Randomized Controlled Trial

Reporting map for an RCT manuscript. Loaded at Phase 0 when the study type is "Randomized
controlled trial". The 25-item CONSORT 2010 checklist is mapped to IMRaD sections below. Phase 8
runs `/check-reporting` against CONSORT; this file is the drafting-side companion.

Conventions imported, not redefined here:
- Table 1 is **descriptive by arm only**, no p-values, no SMD, no asterisks. See
  `references/statistical-conventions.md` (Table 1 → RCT). CONSORT 2010 discourages baseline
  significance testing because randomization makes any imbalance a chance event.
- Figure 1 is the **CONSORT flow diagram**. See `references/tables-figures-house-style.md`.
- Prose rules: `references/anti-ai-rules.md`.
- Voice: first person plural; past tense Methods/Results; present Background/Discussion/
  Conclusions; active voice.

## CONSORT 2010 checklist → manuscript section

| Item | CONSORT topic | Section | Required content |
|---|---|---|---|
| 1a | Title identifies RCT | Title | The title names the design as "randomized" (or "randomised") "controlled trial". |
| 1b | Structured abstract | Abstract | Structured summary of design, methods, results, conclusions per CONSORT for Abstracts. Inline bold labels per the house abstract style. |
| 2a | Background and rationale | Introduction | Scientific background and the explanation of why the trial was warranted. Present tense. |
| 2b | Objectives / hypotheses | Introduction | Specific objectives or pre-specified hypotheses, stated as the primary question. |
| 3a | Trial design | Methods | Trial design (parallel-group, factorial, crossover, cluster) and the **allocation ratio** (e.g. 1:1). |
| 3b | Changes to design | Methods | Important changes to methods after trial start (e.g. eligibility criteria), with the reason. |
| 4a | Eligibility criteria | Methods | Inclusion and exclusion criteria for participants. |
| 4b | Settings and locations | Methods | Settings and locations where data were collected. |
| 5 | Interventions | Methods | Each group's intervention in enough detail to replicate, including how and when administered. |
| 6a | Outcomes | Methods | Completely defined **pre-specified primary and secondary outcome measures**, including how and when assessed. |
| 6b | Changes to outcomes | Methods | Any changes to trial outcomes after the trial began, with reasons. |
| 7a | Sample size | Methods | How sample size was determined: assumed effect size, alpha, power, dropout. |
| 7b | Interim analyses / stopping | Methods | When applicable, interim analyses and the stopping guidelines (e.g. O'Brien-Fleming), and the data monitoring committee. |
| 8a | Randomization: sequence | Methods | Method used to generate the random allocation sequence. |
| 8b | Randomization: type | Methods | Type of randomization; details of any restriction (blocking, block size, stratification). |
| 9 | Allocation concealment | Methods | Mechanism used to implement the sequence (e.g. sequentially numbered opaque sealed envelopes, central allocation), describing steps taken to conceal until assignment. |
| 10 | Implementation | Methods | Who generated the sequence, who enrolled participants, who assigned them to interventions. |
| 11a | Blinding | Methods | Who was blinded after assignment (participants, care providers, outcome assessors) and how. |
| 11b | Similarity of interventions | Methods | If relevant, description of the similarity of interventions (e.g. matching placebo). |
| 12a | Statistical methods | Methods | Methods used to compare groups for primary and secondary outcomes. State **intention-to-treat** as the primary analysis population; define any **per-protocol** population and its role (sensitivity). |
| 12b | Additional analyses | Methods | Methods for additional analyses: subgroup analyses and adjusted analyses, marked as pre-specified or exploratory. |
| 13a | Participant flow | Results | Numbers randomized, receiving intended treatment, and analyzed for the primary outcome, per group. Reported in the flow diagram (Figure 1). |
| 13b | Losses and exclusions | Results | Losses and exclusions after randomization per group, with reasons. |
| 14a | Recruitment dates | Results | Dates defining the periods of recruitment and follow-up. |
| 14b | Why trial ended | Results | Why the trial ended or was stopped. |
| 15 | Baseline data | Results | Table 1: baseline demographic and clinical characteristics for each group. **Descriptive by arm only** (no p, no SMD, no asterisks). |
| 16 | Numbers analyzed | Results | Number of participants (denominator) in each group in each analysis, and whether by original assigned groups (ITT). |
| 17a | Outcomes and estimation | Results | For each primary and secondary outcome: results per group and the **estimated effect size with its 95% confidence interval**. |
| 17b | Binary outcome effect sizes | Results | For binary outcomes, both absolute and relative effect sizes (e.g. risk difference and relative risk) are recommended. |
| 18 | Ancillary analyses | Results | Results of any other analyses performed, distinguishing pre-specified from exploratory. |
| 19 | Harms | Results | All important **harms or unintended effects** in each group, per the CONSORT harms extension. |
| 20 | Limitations | Discussion | Trial limitations addressing sources of potential bias, imprecision, and multiplicity of analyses. Each with direction and magnitude (see below). |
| 21 | Generalizability | Discussion | External validity / applicability of the findings. |
| 22 | Interpretation | Discussion | Interpretation consistent with results, balancing benefits and harms, considering other evidence. |
| 23 | Registration | Other info | Trial registration number and registry name (e.g. ClinicalTrials.gov NCT). |
| 24 | Protocol | Other info | Where the full trial protocol can be accessed, if available. |
| 25 | Funding | Other info | Sources of funding and other support; role of funders. |

## RCT-specific Methods elements (drafting checklist)

Write these explicitly. Reviewers reject when any is vague.

- **Trial design + allocation ratio.** Name the design (parallel, factorial, crossover, cluster)
  and the ratio (1:1, 2:1). Item 3a.
- **Randomization** as three separate sentences, not one:
  1. *Sequence generation* (item 8a-8b): computer-generated, permuted blocks, block size,
     stratification factors.
  2. *Allocation concealment* (item 9): the mechanism that hid the next assignment (central
     web/IVRS, sequentially numbered opaque sealed envelopes).
  3. *Implementation* (item 10): who generated the sequence, who enrolled, who assigned.
  Sequence generation and concealment are distinct. Conflating them is the most common CONSORT
  failure.
- **Blinding** (item 11): state who was blinded (participants, providers, outcome assessors,
  analysts) and the masking method. If open-label, say so and name the blinded outcome
  assessment if any.
- **Intervention detail** (item 5): dose, route, timing, duration, and the comparator (placebo,
  active, standard of care) in replicable detail.
- **Primary and secondary outcomes pre-specified** (item 6a): one primary outcome, defined with
  its measurement instrument and time point. Pre-specification is the defense against outcome
  switching; it must match the registered protocol.
- **Sample size calculation** (item 7a): the assumed control event rate or mean, the target
  effect, two-sided alpha, power, and the inflation for dropout. Cite the source of the assumed
  effect.
- **Interim analyses and stopping rules** (item 7b): the spending function, the number and
  timing of looks, and the data monitoring committee, when applicable.
- **Statistical methods** (item 12a): the primary analysis population is **intention-to-treat**
  (every randomized participant analyzed in the assigned arm). Define the **per-protocol**
  population and use it only as a pre-specified sensitivity analysis, never as the primary
  result. State the model, the handling of missing outcome data, and the multiplicity control
  for secondary outcomes.
- **Registration and protocol** (items 23-24): the trial was registered before enrollment
  (ClinicalTrials.gov NCT, EudraCT, ISRCTN); give the number and the protocol's access point.
  Never fabricate a registration number; if absent, flag it to the user (per the skill's
  anti-hallucination rule).

## Results: CONSORT participant flow

Report the flow in four blocks, mirrored in **Figure 1 (CONSORT flow diagram)**:

1. **Enrollment**, assessed for eligibility, excluded (with reasons), randomized.
2. **Allocation**, allocated to each arm, received allocated intervention, did not receive it
   (with reasons).
3. **Follow-up**, lost to follow-up and discontinued per arm (with reasons).
4. **Analysis**, analyzed for the primary outcome per arm, excluded from analysis (with
   reasons).

Then:
- **Baseline table (Table 1)** descriptive by arm only.
- **Primary outcome** with the effect size and its 95% CI; for binary outcomes report both
  absolute (risk difference) and relative (relative risk / odds ratio) measures.
- **Harms / adverse events** per arm (item 19), including serious adverse events and the
  denominator each rate is computed on.

Every number traces to a `02_analysis/tables/*.csv` cell. A direction reversal or a
p<0.05 ↔ p≥0.05 crossing between CSV and prose is a P0 blocker.

## CONSORT-AI extension (when the intervention is an AI system)

If the trial evaluates an AI or machine-learning intervention, layer **CONSORT-AI** (2020) on
top of CONSORT 2010 and run `/check-reporting` against it too. Add to Methods/Results:

- The intended use of the AI intervention and the version evaluated.
- Input data requirements and how inputs were acquired, selected, and handled (poor-quality or
  unavailable inputs).
- The integration into the trial setting and the on-site human-AI interaction (who acted on the
  output, and the level of expertise required).
- How AI-generated errors and performance failures were identified and managed.
- Whether and how the algorithm or its inputs changed during the trial.
- Analysis of performance errors and the AI's contribution to any harm.

(The skill's SKILL.md already notes CONSORT-AI for AI interventions; this expands the items.)

## Limitations typical of RCTs

State each with **direction and likely magnitude**, not just the name (anti-ai-rules: no listing
without direction). Common ones:

- **External validity / generalizability.** A single-center or narrow-eligibility trial may not
  transfer to other ICU case-mixes; the effect could be smaller in sicker or older populations
  than the enrolled sample.
- **Blinding limits.** An open-label or partially blinded design risks performance and
  ascertainment bias toward the intervention for subjective outcomes; state which outcomes were
  objective (e.g. mortality) and therefore robust to it.
- **Sample size and power.** If the trial was powered for the primary outcome only, secondary
  and subgroup analyses are underpowered; a non-significant secondary result does not establish
  no effect.
- **Early stopping.** A trial stopped early for benefit tends to overestimate the effect size;
  flag the inflation direction.
- **Loss to follow-up / missing outcome data.** State whether attrition was differential by arm
  and the direction it would bias the ITT estimate.
- **Multiplicity.** Multiple secondary outcomes without alpha control inflate false positives;
  state the correction applied or label the analyses exploratory.
