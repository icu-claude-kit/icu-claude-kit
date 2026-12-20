# PRISMA 2020: Systematic Review / Meta-analysis

Reporting map for a systematic review or meta-analysis manuscript. Loaded at Phase 0 when the
study type is "Systematic review / meta-analysis". The 27-item PRISMA 2020 checklist is mapped to
sections below. Phase 8 runs `/check-reporting` against PRISMA 2020; this file is the
drafting-side companion.

Conventions imported, not redefined here:
- Figure 1 is the **PRISMA 2020 flow diagram**. See `references/tables-figures-house-style.md`.
- Number reporting formats (effect [95% CI], I², etc.): `references/statistical-conventions.md`.
- Prose rules: `references/anti-ai-rules.md`.
- Voice: first person plural; past tense Methods/Results; present Background/Discussion/
  Conclusions; active voice.

## PRISMA 2020 checklist → manuscript section

| Item | PRISMA topic | Section | Required content |
|---|---|---|---|
| 1 | Title | Title | Identifies the report as a systematic review (and meta-analysis if pooled). |
| 2 | Abstract | Abstract | Structured summary per the PRISMA 2020 for Abstracts checklist (objectives, eligibility, sources, methods, results, conclusions, registration). |
| 3 | Rationale | Introduction | Rationale for the review in the context of existing knowledge. Present tense. |
| 4 | Objectives | Introduction | An explicit statement of objectives or questions, framed as **PICO** (Population, Intervention/Exposure, Comparator, Outcomes). |
| 5 | Eligibility criteria | Methods | Inclusion and exclusion criteria, grouped by PICO and study design, and how studies were grouped for synthesis. |
| 6 | Information sources | Methods | All databases, registers, and other sources searched, with the date each was last searched. |
| 7 | Search strategy | Methods | The **full search strategy for at least one database**, including all filters and limits (the rest in a supplement). |
| 8 | Selection process | Methods | How many reviewers screened each record, whether independently, and any automation tools used. **Two reviewers, independent screening** with conflict resolution. |
| 9 | Data collection process | Methods | How data were collected from reports, how many reviewers, independence, and any automation. |
| 10a | Data items: outcomes | Methods | All outcomes for which data were sought; which results were sought when multiple were available. |
| 10b | Data items: other | Methods | All other variables sought (e.g. participant, intervention, funding characteristics). |
| 11 | Risk of bias | Methods | The tool(s) used to assess risk of bias, how many reviewers, independence: **RoB 2** for RCTs, **ROBINS-I** for non-randomized studies, **QUADAS-2** for diagnostic accuracy. |
| 12 | Effect measures | Methods | The effect measure(s) used for each outcome (risk ratio, odds ratio, mean difference, standardized mean difference, hazard ratio). |
| 13a | Synthesis: eligibility | Methods | The process to decide which studies were eligible for each synthesis (tabulating against planned groups). |
| 13b | Synthesis: preparation | Methods | Methods to prepare data (handling missing summary statistics, conversions). |
| 13c | Synthesis: tabulation | Methods | Methods to tabulate or visually display individual study results and syntheses. |
| 13d | Synthesis: statistics | Methods | The synthesis method. If meta-analysis: the model (**random-effects vs fixed-effect**), the package, and the **heterogeneity** metrics (**I²**, **tau²**, Cochran Q). |
| 13e | Heterogeneity exploration | Methods | Methods to explore causes of heterogeneity: **subgroup analysis, meta-regression, sensitivity analysis**, pre-specified. |
| 13f | Sensitivity analyses | Methods | Any sensitivity analyses to assess robustness of the synthesized results. |
| 14 | Reporting bias | Methods | Methods to assess risk of bias due to missing results (**funnel plot, Egger's test**) when ≥ 10 studies. |
| 15 | Certainty assessment | Methods | Methods to assess **certainty of evidence (GRADE)** for each outcome. |
| 16a | Study selection results | Results | Numbers screened, assessed, included, excluded at each stage; reported in the flow diagram (Figure 1). |
| 16b | Excluded studies | Results | Studies that seemed to meet criteria but were excluded, with reasons. |
| 17 | Study characteristics | Results | Characteristics of each included study (the study-characteristics table). |
| 18 | Risk of bias in studies | Results | Risk-of-bias assessment per included study (traffic-light / summary plot). |
| 19 | Results of individual studies | Results | For each study and outcome: the summary statistic and its precision (CI), ideally as forest-plot data points. |
| 20a | Synthesis: characteristics | Results | For each synthesis, the contributing studies and their characteristics. |
| 20b | Synthesis: results | Results | The pooled estimate with its CI and the heterogeneity (I², tau²); shown as **forest plots**. |
| 20c | Heterogeneity investigation | Results | Results of subgroup, meta-regression, and sensitivity analyses. |
| 20d | Reporting-bias results | Results | Results of the assessment of reporting bias (funnel plot, Egger). |
| 21 | Certainty of evidence | Results | The certainty (GRADE) for each outcome, as a **summary-of-findings table**. |
| 22 | Discussion | Discussion | Interpretation in the context of other evidence. Present tense. |
| 23a-d | Limitations | Discussion | Limitations of the evidence (risk of bias, inconsistency, imprecision) and of the review process; each with direction and magnitude. |
| 24a | Registration | Other info | Registration number and registry (**PROSPERO**), or a statement that the review was not registered. |
| 24b | Protocol | Other info | Where the protocol can be accessed, or a statement that none was prepared. |
| 24c | Protocol amendments | Other info | Amendments to the registered/protocol information, with reasons. |
| 25 | Support | Other info | Sources of financial and non-financial support; role of funders. |
| 26 | Competing interests | Other info | Competing interests of the authors. |
| 27 | Data availability | Other info | Availability of data, code, and other materials (extraction forms, analytic data). |

## SR/MA-specific Methods elements (drafting checklist)

- **PICO eligibility** (items 4-5): state Population, Intervention/Exposure, Comparator, Outcomes,
  and the eligible study designs. Every inclusion/exclusion rule maps to one PICO element.
- **Information sources + full search strategy** (items 6-7): name every database (MEDLINE/PubMed,
  Embase, Cochrane CENTRAL, Scopus) with the last-searched date, plus registers and grey
  literature. Paste the **complete strategy for at least one database** (item 7) in Methods or a
  supplement, line-numbered with Boolean operators and limits.
- **Study selection** (item 8): **two reviewers screen independently** at title/abstract and at
  full text; resolve conflicts by discussion or a third reviewer. Report the tool (Rayyan,
  Covidence) and inter-reviewer agreement if computed.
- **Data extraction** (items 9-10): a piloted extraction form, two extractors, independence, and
  the contact-author protocol for missing data.
- **Risk-of-bias tools** (item 11): choose by design, **RoB 2** (randomized trials),
  **ROBINS-I** (non-randomized exposures/interventions), **QUADAS-2** (diagnostic accuracy). Two
  assessors, independent.
- **Effect measures + synthesis** (items 12-13): the effect measure per outcome, then the
  synthesis model. For meta-analysis state **random-effects** (DerSimonian-Laird or REML) vs
  **fixed-effect**, with the justification (random-effects when clinical/methodological diversity
  is expected). Report **heterogeneity** as **I²** and **tau²** (and Q). Pre-specify
  **subgroup** and **sensitivity** analyses and any **meta-regression**.
- **Certainty of evidence** (item 15): **GRADE** per outcome, rating down for risk of bias,
  inconsistency, indirectness, imprecision, and publication bias.
- **Reporting bias** (item 14): **funnel plot** and **Egger's test** for asymmetry, only when
  **≥ 10 studies** contribute to a synthesis (fewer studies make the test underpowered and
  unreliable).

## Results: PRISMA flow and synthesis

- **PRISMA 2020 flow diagram (Figure 1)**: records identified per source, duplicates removed,
  records screened/excluded, reports sought/not retrieved, reports assessed/excluded with
  reasons, studies included. Use the PRISMA 2020 template (separate boxes for database/register
  vs other methods).
- **Study-characteristics table** (item 17): one row per included study (design, N, population,
  exposure/intervention, comparator, outcome, follow-up).
- **Forest plots** (item 20b): per-study effect and CI, the pooled estimate, and the
  heterogeneity statistics printed on the plot.
- **Heterogeneity** (items 20b-c): report **I²** with its interpretation band and **tau²**, then
  the subgroup/sensitivity/meta-regression results.
- **GRADE summary-of-findings table** (item 21): per outcome, the number of studies and
  participants, the pooled effect, and the certainty rating with the reasons for downgrading.

## PRISMA-DTA (diagnostic-accuracy reviews)

If the review pools **diagnostic test accuracy** (sensitivity/specificity, AUROC), report against
**PRISMA-DTA** instead of (on top of) PRISMA 2020, and run `/check-reporting` against it. Key
differences: paired sensitivity/specificity as the effect measures, **QUADAS-2** for risk of bias,
a **bivariate / HSROC** model for the synthesis, and SROC-curve plots in place of a single forest
plot.

## PROSPERO registration and protocol

Register the protocol on **PROSPERO** before screening starts; give the registration number
(item 24a) and where the protocol is accessible (item 24b). Report any amendment with its reason
(item 24c). If the review was not registered or had no protocol, state that plainly. Never
fabricate a PROSPERO ID; if absent, flag it to the user (per the skill's anti-hallucination
rule).

## Meta-analysis numerical-integrity warnings

The pooled numbers are the most scrutinized and the easiest to get wrong. Hard rules:

- **Every pooled estimate traces to an extraction CSV cell.** The per-study effect sizes,
  variances, and event counts live in `02_analysis/tables/*.csv` (the extraction table). The
  forest plot, the pooled estimate, I², and tau² are all computed from that CSV. No pooled number
  is hand-typed in prose.
- **Re-derive, do not transcribe.** If a study reports an effect on a different scale (e.g. mean
  difference vs SMD, OR vs RR), record the conversion in the script with the formula and the
  source cell. A literal in a `.R`/`.py` script without a CSV-coordinate comment is a flag.
- **A direction reversal** between the extraction CSV and the forest plot or the text is a P0
  blocker. So is a heterogeneity or pooled-estimate value in prose that does not match the model
  output.
- **Re-run reproducibly.** Set a seed for any bootstrap CI or permutation test. The number of
  studies and participants in the GRADE table must equal the number contributing to the
  corresponding forest plot.
