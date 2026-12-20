# Statistical Conventions

Reporting rules for every number in the manuscript. The `02_analysis/tables/*.csv` files are the
single source of truth; prose pulls from them and never hand-types a value.

## Data reporting formats

| Datum | Format | Example |
|---|---|---|
| Continuous variable | median [IQR] | 66 [55-75] years |
| Continuous (normal) | mean (SD) | 24.1 (3.8) |
| Categorical variable | n (%) | 331 (65.4%) |
| Odds ratio | OR [95% CI] | 1.88 [0.97-3.64] |
| Hazard ratio | HR, 95% CI | HR 1.25, 95% CI 1.02-1.54 |
| AUROC | value [95% CI] | 0.75 [0.70-0.79] |
| p (below threshold) | p < 0.001 | n/a |
| p (exact) | p = 0.046 | n/a |
| Standardized mean difference | SMD | 0.34 |

Rules:
- Pick **one** central-tendency format (median [IQR] **or** mean (SD)) and use it throughout.
- OR and HR always carry their CI. Never report them alone.
- Never write "p = NS". Report the numeric value.
- Denominators: within a baseline table use **one denominator per column**, the full group n (for example total 506, group A 79, group B 427), not "non-missing" on some rows and the full n on others. A row with material missingness gets a missing-data note, not a silently reduced denominator (mixing them is what produced the HFrEF 14.8%-on-480 vs 14.0%-on-506 inconsistency).
- Decimals: percentages to 1 decimal, OR/HR/sHR/SMD to 2, p to 3 (or "< 0.001"). The **identical value appears in every location**, prose, tables, abstract and supplementary carry the same one-decimal figure. Never round a percentage to a whole number in the prose ("65%" when the table shows "65.4%"); recompute each in-text *n (%)* from its count and denominator so it matches the table exactly.

## Units

- **Vasopressors and inotropes** (norepinephrine, epinephrine, dopamine, dobutamine,
  phenylephrine, etc.): dose in **µg/kg·min**, with the micro sign **µ** (never "mcg", "ug", or
  spelled out) and a **middle dot `·`** for the composite unit, never the asterisk (`µg/kg*min`),
  which collides with footnote markers. Use this exact unit everywhere: body text, tables, figure
  axes, and supplementary.
- Agents dosed natively in other units keep them: vasopressin in U/min, angiotensin II in
  ng/kg·min. Do not force µg/kg·min on these.
- Keep other ICU units SI and consistent across the manuscript: lactate mmol/L, MAP mmHg,
  creatinine in one unit throughout (mg/dL or µmol/L).

## Models by outcome type

| Outcome | Primary model |
|---|---|
| Binary | multivariable logistic regression → OR [95% CI] |
| Time-to-event | Cox proportional hazards → HR [95% CI]; check PH assumption |
| Continuous | linear regression → β [95% CI] |
| Diagnostic / discrimination | AUROC [95% CI], optimal threshold, sensitivity/specificity |
| Repeated measures | mixed-effects model |

State covariates and the selection criterion. Report the software and version.

## Time-varying exposures: do not summarise a changing exposure with one number

Applies whenever the exposure itself changes during the ICU course: delivered CRRT dose, vasopressor
dose, sedation depth, ventilator settings, transfusion rate, antibiotic exposure, fluid balance.

**The trap.** Collapsing the whole course into one fixed value (mean delivered dose, cumulative
balance, peak dose) and feeding it to a standard Cox or logistic model. That summary is contaminated
two ways. First, reverse causation: the exposure often drops *because* the patient is deteriorating
(filter clots, circuit down-time, hypotension forcing interruption, transfer to theatre), so a low
whole-course mean is a marker of a bad course, not its cause. Second, time-varying confounding by
indication: severity at time t drives both the exposure at t+1 and death, while the exposure at t
also drives later severity, a confounder that is simultaneously a mediator. No amount of baseline
adjustment fixes this, and conditioning on the post-baseline severity blocks part of the effect.

**What to do.** Model the exposure as time-varying and estimate it with a marginal structural model
(inverse probability of treatment weights, plus censoring weights when drop-out is informative),
updating exposure and confounders in clinically meaningful blocks. Report the weight distribution
and whether weights were stabilised and truncated. Where an MSM is not feasible, say the estimate is
associational under a fixed-exposure assumption and name the direction of the likely bias.

**Report both, and declare which is primary.** When a fixed-exposure model and a time-varying model
disagree, publishing only the one that agrees with the narrative is the failure mode. Present both,
name the primary in the SAP before unblinding/lock, and let the discussion carry the discrepancy.

**Worked example (Faria & Libório 2025, as dissected by Mei 2026, Crit Care 30:473; verify against the source before reuse).** For CRRT
delivered dose below 13 mL/kg/h and mortality, the conventional Cox on whole-course mean dose gave
HR 1.70 (95% CI 1.16-2.49) while the marginal structural model with 3-day blocks gave HR 1.08
(95% CI 0.74-1.58); the authors concluded time-dependent adjustment nullified the baseline
association. A later meta-analysis pooled the Cox estimate and reported a mortality threshold at
13 mL/kg/h (pooled 1.72, 95% CI 1.31-2.24, I2 = 0%); pooling the MSM estimate instead gives 1.369
(95% CI 0.862-2.172, p = 0.183) with I2 rising to 66.8%. Same data, opposite clinical message.

**Corollary for evidence synthesis.** When a primary study publishes more than one adjusted
estimate, which one gets extracted is a researcher degree of freedom that can create or destroy a
threshold. Pre-specify the selection rule (prefer the estimate that addresses the confounding
structure of the question, normally the time-varying one), state it explicitly per PRISMA item 10a,
and run the alternative as a sensitivity analysis. A heterogeneity statistic of I2 = 0% that only
holds for one choice of estimate is a property of the choice, not of the evidence.

## Missing data

- Report the missingness rate per key variable.
- < 10% missing → complete-case analysis is acceptable, stated explicitly.
- ≥ 10% → multiple imputation (MICE or similar); describe the imputation model.
- Name the missingness assumption (MCAR / MAR) and its limitation.

## Table 1 (baseline characteristics): policy

The presentation differs by study type. Default journal style: **Critical Care**. The frozen
decision:

### Observational (retrospective / prospective)
- Columns: **Overall + groups** (by primary outcome, e.g. survivors vs non-survivors, OR by
  exposure level, e.g. dose tertiles, per the SAP).
- Significance: a **p-value column** (the Critical Care convention; verified in published Critical
  Care research articles). "< 0.001" for small p, otherwise the exact value to 3 decimals. **No
  asterisks on the variable name.** A descriptive table that only profiles subsets without an
  inferential comparison omits the p column.
- **No SMD column by default.** A plain observational Table 1 stays Overall + groups + p column.
- **Propensity-score analyses:** add a **standardized mean difference (SMD)** column as the
  balance diagnostic, reported before and after matching/weighting; flag |SMD| > 0.10 as residual
  imbalance (Austin 2009), alongside the p column where one applies.
- Exception (manuscript matching only): for a target journal that bans p-values in baseline tables,
  switch to the **asterisk → footnote-p** variant (`* p < 0.05, ** p < 0.01, *** p < 0.001`, no p
  column). That is the exception, not the default, a p-column in baseline tables can conflate
  statistical significance with confounder relevance, but Critical Care reports it.

### RCT
- Columns: **descriptive by arm only**. No p-values, no SMD, no asterisks. CONSORT 2010
  discourages baseline significance testing: randomization makes any difference chance, so
  testing it is incoherent (Altman 1985).

## Sensitivity analyses

Pre-specify in the SAP. Report each promised analysis in Results, even when it undercuts the
headline. A promised-but-absent analysis is a HALT.
