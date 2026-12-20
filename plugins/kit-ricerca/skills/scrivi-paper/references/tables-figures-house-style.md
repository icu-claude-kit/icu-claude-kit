# Tables & Figures: House Style (frozen)

Default journal style: **Critical Care (Springer Nature, journal 13054)**. Every paper's tables and
figures follow the Critical Care conventions below unless manuscript matching re-formats to a
different target. Source of truth for numbers: `02_analysis/tables/*.csv` and
`02_analysis/figures/`. Numbers in the rendered table must equal the CSV cell exactly.

Verified against published Critical Care research articles (e.g. Patricio et al. *Crit Care*
2019;23:27) and the journal's author instructions (Springer Nature 13054): tables are editable
Word objects, **no colour or shading**, parts highlighted with superscript / lettering / symbols /
bold explained in the table legend; descriptive tables that compare groups carry a **p-value
column** (not asterisks); figures are referenced as **"Fig. N"** with the legend in the manuscript
text.

## Tables

**Generation (R).** Build Table 1 and regression tables with `gtsummary` (`tbl_summary(by = ...)`, `tbl_regression(exponentiate = TRUE)`), then `as_flex_table()` and apply the frozen house style below (no shading; p-value column; superscript/symbol notes explained in the legend). Numbers must still equal `02_analysis/tables/*.csv`. This replaces hand-building the tables.

### Table 1: baseline characteristics

Fixed row order:
1. Demographics (age, sex).
2. Severity scores (SOFA, APACHE II, SAPS II) as applicable.
3. Comorbidities.
4. Admission diagnosis / source of infection.
5. Baseline variables relevant to the exposure.
6. Missing-data row when relevant.

Columns and significance (Critical Care default): per `statistical-conventions.md` Table 1 policy.
- **Observational, groups compared:** Overall + groups + a **p-value column** (Critical Care
  convention; "< 0.001" for small p). No asterisks on the variable name. A descriptive table that
  only profiles subsets without an inferential comparison omits the p column.
- **Propensity-score / matched:** add a **standardized mean difference (SMD)** column as the
  balance diagnostic (flag |SMD| > 0.10), alongside the p column where one applies.
- **RCT:** descriptive by arm only, no p-values, no SMD, no asterisks (CONSORT 2010).

Cell formats: mean ± SD ("62 ± 16"), median [IQR] ("5 [1-6]"), n (%) ("419 (66.2%)", one decimal,
identical to the prose). State the central-tendency descriptor once (in the legend, or carried in
the row label, e.g. "Age, years" with a format note). Keep one central-tendency format throughout
the paper.

**Outcomes never appear in the initial descriptive table (Table 1).** Table 1 carries baseline
demographics, severity scores, comorbidities, infection source and exposure variables only. Every
outcome, mortality, length of stay, complications, recurrence, goes in a **dedicated outcomes
table** (a separate Table, e.g. a dedicated Table 4) with its own p-value column.

### Table 2+: outcomes and models

One row per outcome / predictor. Report the **unadjusted** and **adjusted** estimate side by
side: OR [95% CI] or HR [95% CI], each with an **exact p-value column**. Define the model and its
covariates in the legend. Model tables always keep the estimate + CI + p; never convert these to
asterisks.

**Significance presentation (Critical Care):** every table that tests differences carries a
**p-value column**, descriptive between-group tables and model tables alike. Asterisks on the
variable name are **not** the Critical Care style; the p column carries significance. (For a target
journal that bans p-values in baseline tables, manuscript matching can switch to the asterisk →
footnote-p variant; that is the exception, not the default.)

### Table legend anatomy (Critical Care order)

The legend sits **below** the table. Critical Care leaves the test description to Methods, so the
legend is short, abbreviations carry most of it. Order:
1. **Data-format line (brief, optional)**, "Data are mean ± SD, median [IQR], or n (%)." Add the
   test only if the table needs it standalone; otherwise Methods covers it.
2. **Symbol / superscript-letter keys**, meaning of any cell flagged with a superscript lowercase
   letter or symbol (e.g. a per-variable n that differs). Asterisks are not used for cell notes.
3. **Model note (model tables)**, the model, its covariates, the estimate unit (per SD, per unit),
   the reference category, and n.
4. **Estimation / unit notes**, "eGFR by CKD-EPI 2021; urine osmolality estimated (Dorwart), not
   measured."
5. **Abbreviations**, final italic line, **each abbreviation immediately followed by its
   expansion, items comma-separated, no "Abbreviations:" label, no bold**
   (e.g. "*ICU* intensive care unit, *CA* cardiac arrest, *CPR* cardiopulmonary resuscitation").

Critical Care / Springer Nature rules baked in: tables are **editable Word table objects**, never
images or spreadsheet files; **no colour, no shading**; parts highlighted only with superscript,
numbering, lettering, symbols, or bold, explained in the legend; no commas as numeric separators.
A table shorter than one page sits in the text at its citation; a longer one goes at the end.

### Rendering modes (the agreed two-stage style)

| Stage | Style |
|---|---|
| Drafting → final manuscript | **full gridlines**: all outer + inner borders, single 0.5 pt black, **no colour, no shading** (the standard clinical-journal style) |
| Submission | journal-adapted at manuscript matching |

Keep **full gridlines through the final draft**, the earlier "convert to three-line for the final"
step is dropped; adopt the reference article's full-bordered style. Any **added table clones the
style of the existing analogous table** (borders, header **bold**, column widths, title/legend
formatting) rather than a generic default, never build a supplementary table with Word's "Normal
Table". The **title is bold above** the table; the **legend is italic below**. Let manuscript
matching apply the journal's own table spec. Keep both the CSV and the rendered table in sync.
Table **title goes above** the table: "Table N Title", Arabic numeral, no period after the number,
sentence case, short noun phrase, no terminal period.

## Figures

### Reference and label

Refer to figures in the text and in the legend as **"Fig. N"** (abbreviated; "(Fig. N)"
parenthetical), the Critical Care / BMC convention, not "Figure N".

### Palette and fonts
- **Wong colorblind-safe palette** with a **fixed group→color mapping** reused across every
  paper: group A blue `#0072B2`, group B vermillion `#D55E00`, group C bluish-green `#009E73`,
  group D orange `#E69F00`, plus black `#000000` for reference lines. Colour is allowed in figures
  (unlike tables), but every figure must still read in grayscale.
- Sans-serif labels (Arial/Helvetica), ≥ 8 pt at final print size.
- White background, no 3D, no heavy gridlines, no chartjunk. Only axis labels and data keys sit on
  the image; no title baked onto the figure.

### Figure legend anatomy (Critical Care)

The legend lives in the manuscript text, not baked into the image. Default placement: figures embedded in the main DOCX in a Figures section after
the tables, each as legend (bold label + title + legend text) ABOVE the image, then the figure's
abbreviation list with expansions BELOW the image. No separate figure files and no end-of-text
Figure legends section unless the target journal requires it. Structure each legend as:
1. **Bold "Fig. N" + a descriptive title sentence**, what is plotted, the population, the time
   point (Critical Care uses a full descriptive sentence, e.g. "Kaplan-Meier plot of survival in
   the matched ECPR and CCPR groups at 3 months").
2. **What every mark means**, line = median, shaded band = IQR or 95% CI, square = point estimate,
   whisker = CI; state the n.
3. **The statistical test / model and its result** where one is shown, "Differences were tested
   using the stratified log-rank test and quantified using Cox regression" (log-rank p, HR, etc.).
4. **Panel labels** a, b, c (lowercase), each referenced.
5. **Abbreviations**, defined inline at first use in parentheses ("extracorporeal cardiopulmonary
   resuscitation (ECPR)"), or a trailing comma-separated abbreviation list in the same style as the
   table legend.

Keep the legend concise (SpringerOpen guidance). The figure must stand alone and read in grayscale.

### Resolution and files
- Vector (EPS or PDF) for line art (ROC, forest, Kaplan-Meier, calibration, flow diagrams) where
  possible; otherwise raster line art at ≥ 600 DPI.
- 300 DPI for halftone (photographs, screenshots).
- One figure per file, each < 10 MB.

### Standard figure set per study type
| Study type | Figure 1 | Figure 2+ |
|---|---|---|
| Retrospective / prospective observational | STROBE-style flow diagram | primary result (forest / ROC / Kaplan-Meier) |
| RCT | CONSORT flow diagram | primary outcome over time / forest of subgroups |
| Systematic review / meta-analysis | PRISMA 2020 flow diagram | forest plot (+ funnel, + GRADE summary) |

### Files
- Generate via `/make-figures` with `--study-type` from Phase 0.
- Naming: `figure_1_flow.png`, `figure_2_<result>.png`, etc.
- Write `02_analysis/figures/_figure_manifest.md` (figure number, file, caption draft).
- Seed any bootstrap/resampled figure for reproducibility.

### Journal AI-image policy (check before generating)
Several journals restrict AI-generated images (JACC family and NEJM prohibit; Radiology/Nature/
Lancet allow with disclosure). For an unknown target, treat as prohibited. Prefer data-driven
matplotlib/R figures and Servier Medical Art (CC BY 4.0) over any generative-AI image. See
`/make-figures` for the full policy table.
