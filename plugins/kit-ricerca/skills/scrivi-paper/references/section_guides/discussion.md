# Section Guide: Discussion

The Discussion is the section reviewers attack first and hardest. Draft it third, after Methods
and Results, when every number is frozen in `02_analysis/tables/*.csv`. The Discussion interprets
those numbers; it introduces no new ones (`references/statistical-conventions.md`: no new data in
Discussion). Voice and tense follow `references/anti-ai-rules.md`: first person plural, present
tense, active voice. Style follows `references/style-reference.md` (default prose style).

## Inverted-funnel structure

The Discussion goes from your specific result outward to the field, then back down to a single
citable claim. Six movements, in order. Sections 2 and 5 carry the most reviewer risk.

```
(1) Summary, your primary finding + its number, restated once
(2) Context, 2-3 anchor-paper comparisons (agree / disagree + why)
(3) Implications, concrete, scoped to what the endpoint supports
(4) Limitations, STROBE 19; each bias with direction + magnitude
(5) Strengths, optional, or fold into the close of (4)
(6) Conclusion, 1-2 sentences, citable, NOT "further studies are needed"
```

### (1) Summary paragraph

Open with the specific primary finding and its number. Never "In this study we found that..."
and never "In this study, we showed...". State the result as a sentence a reader could quote.

- Yes: "In adults with septic shock, a peak norepinephrine dose above 0.75 µg/kg/min was
  associated with ICU mortality (adjusted OR 1.88, 95% CI 0.97-3.64)."
- No: "In this study, we found that norepinephrine dose was related to mortality."

Restate the key findings without repeating every number from Results. The primary estimand carries
its full statistic (point estimate + CI); secondary findings get a clause, not a re-listing. If you
catch yourself re-typing Table 2, stop. Results already reported it; the Summary names it.

Pull the primary number from its CSV cell, the same value that appears in Results, the abstract,
and the table. A mismatch across these four is a P0 blocker.

### (2) Context: anchor-paper comparisons

Two to three paragraphs, one anchor paper each. An anchor paper is a study close enough to yours
in population, exposure, or design that a reader expects you to address it. Each paragraph does
four things:

1. State the prior study's finding with its citation: "Author et al. [N] reported..." (named
   author, not "studies have shown"; see `references/anti-ai-rules.md`).
2. State whether your result agrees or disagrees.
3. When it disagrees, give the methodological or population reason: different case mix, different
   exposure definition, single- vs multi-centre, era effect, outcome timing, model specification.
4. Close the paragraph on what the comparison settles, not on a generic transition.

Disagreement is where reviewers look for hand-waving. Name the specific mechanism for the
discrepancy. "Our cohort was older (median 66 vs 58 years) and defined shock by Sepsis-3 rather
than Sepsis-2, which raises the baseline severity and plausibly the dose threshold" beats "results
may differ due to population heterogeneity."

Cite only verified references accumulating in `03_refs/references.ris`. Never invent a reference
string in prose; markers stay `[N]`-numbered placeholders until Phase 8 verification.

### (3) Clinical implications

Concrete, not generic. Tie the implication to a decision an intensivist makes at the bedside or to
a design choice for the next study. Bound it by the endpoint (see the scope rule below).

- Concrete: "A peak dose above this threshold could flag patients for earlier consideration of
  adjunctive vasopressors or a goals-of-care discussion, a hypothesis that a prospective design
  could test."
- Generic (cut it): "These findings have important implications for clinical practice."

If the honest implication is "this changes nothing yet, but it sharpens the question for a trial,"
write that. It is more credible than an inflated claim.

### (4) Limitations: dedicated subsection (STROBE item 19)

A `Limitations` subsection inside the Discussion. This is the single highest-yield paragraph for
surviving review. The rule that separates a serious limitations paragraph from a checkbox one:
**every bias states its direction and its likely magnitude, not just its name.**

For each limitation, answer three questions:

1. Which way does it push the estimate? Toward the null or away from it?
2. How large is the plausible distortion? Small enough to ignore, or large enough to explain the
   finding?
3. What, if anything, bounds it? A sensitivity analysis, an E-value, a comparison to a known
   confounder's strength.

| Weak (name only) | Strong (name + direction + magnitude) |
|---|---|
| "This was a single-centre retrospective study." | "Single-centre design limits external validity; our case mix (Sepsis-3, median SOFA 9) is sicker than community ICUs, so the dose threshold may sit lower elsewhere." |
| "Residual confounding is possible." | "Unmeasured confounding by illness trajectory would bias the dose-mortality association away from the null; an E-value of 2.1 means a confounder would need an association stronger than [named comorbidity] to nullify it." |
| "Some data were missing." | "Lactate was missing in 12% (`table 1.csv`); under MAR we used multiple imputation, but if missingness tracked sicker patients the association is conservatively biased toward the null." |

Order limitations by how much they threaten the conclusion, worst first. Do not bury the design
limitation that a reviewer will raise; raise it yourself and bound it.

Close the subsection on the study's strengths, two at most: the feature that makes the result hard
to dismiss (sample size, granular exposure data, complete outcome ascertainment, pre-specified
SAP). Strengths are not a victory lap; they are the reason the limitations do not sink the paper.

### (5) Strengths (optional)

If the strengths run longer than the close of (4), give them their own short paragraph. Otherwise
fold them into the end of Limitations. Either way, two concrete strengths beat a list of three
generic ones (`references/anti-ai-rules.md`: forced rule of three).

### (6) Conclusion

One or two sentences. A statement another author could cite, scoped exactly to the endpoint.
The final sentence is NOT "further studies are needed." That phrase ends the section on the field's
ignorance instead of your contribution; reviewers read it as a non-conclusion.

- Yes: "In septic shock, peak norepinephrine dose carries prognostic information beyond established
  severity scores and is a candidate marker for early risk stratification."
- No: "Further studies are needed to confirm these findings."

If a future-work pointer matters, attach it as a subordinate clause to a positive claim ("...a
candidate marker that a prospective cohort could validate"), never as the standalone last line.

## Endpoint ↔ conclusion scope rule (hard)

The conclusion may not claim more than the endpoint design licenses. Match the verb to the design.

| Your endpoint | You MAY claim | You may NOT claim |
|---|---|---|
| Cross-sectional association | "was associated with", "correlated with" | "causes", "leads to", "predicts" prospectively |
| Surrogate / intermediate outcome | an effect on the surrogate | a patient-important outcome (mortality, function) |
| Single time-point measurement | a snapshot relationship | a trajectory or temporal sequence |
| Observational cohort | adjusted association, hazard | treatment efficacy, "should treat" |

A cross-sectional or surrogate endpoint cannot license a prognostic or patient-care-directive
claim. If the analysis measured an association at one time point, the Discussion cannot tell
clinicians to change management; it can say the association warrants a prospective test. Police
every modal verb in (3) and (6) against this table. A scope violation is a P0 fix, not a wording
preference.

## Discussion-specific anti-AI patterns

Apply `references/anti-ai-rules.md` in full, then hit these four first (they cluster in
Discussions):

- **Significance inflation.** "Striking", "dramatic", "remarkable", "profound" attached to a
  modest effect. Let the number carry the weight; an OR of 1.88 with a CI crossing 1 is not
  "striking."
- **Forced rule of three.** "This finding has implications for diagnosis, prognosis, and
  treatment." Cut to the one or two that the data support.
- **Generic conclusions.** "These findings pave the way", "open new avenues", "have far-reaching
  implications." Replace with the specific next step or cut.
- **"Interestingly" / "Notably" / "Importantly" as openers.** If a finding is interesting, the
  finding shows it; the adverb is filler. Delete and start with the subject.

Also watch the closing -ing analysis ("...mortality, highlighting the prognostic value of dose")
and copula avoidance ("dose serves as a marker"). End the sentence at the fact; "dose is a marker."

## Writer → critic → fixer loop

Per SKILL.md Phases 4-7, loop up to 3 rounds, then run the anti-AI pass and `/humanize`.

1. **Writer.** Draft the six movements from the outline, the SAP, and the CSV tables. Every number
   in the Summary traces to a CSV cell. Citations stay `[N]` placeholders.
2. **Critic.** Score against this checklist, line-level:
   - Does the Summary open with the specific primary finding + its number (not "In this study")?
   - Are there 2-3 anchor comparisons, each with citation, agreement/disagreement, and a reason
     for any discrepancy?
   - Are implications concrete and scope-legal under the endpoint table?
   - Does every limitation state direction AND magnitude, ordered worst-first, closing on ≤2
     strengths?
   - Is the conclusion citable, scoped, and NOT ending on "further studies are needed"?
   - Any new number that is not in Results / the CSVs? (Must be zero.)
   - Any modal verb exceeding the endpoint's scope?
   - Anti-AI density < 2.0 / 1000 words on the four Discussion patterns?
3. **Fixer.** Revise against the critic's line notes. Re-check the number trace and the scope table
   after each pass. Stop when the checklist is clean or after round 3, then run the anti-AI pass
   and `/humanize` for that section.
