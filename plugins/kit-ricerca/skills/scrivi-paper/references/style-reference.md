# Style Reference

The default prose backbone for every manuscript. These are defaults the user can override, for
example by supplying a published article of their own as a style model.

## Prose style

- IMRaD with section headings in UPPERCASE, subsections in Title Case.
- First person plural throughout ("We aimed", "We included", "We found").
- Past tense for Methods and Results; present for Background, Discussion, Conclusions.
- Continuous variables median [IQR]; categorical n (%); OR and HR always with 95% CI.
- Vancouver numbered references; journal names abbreviated MEDLINE style.
- Structured abstract with inline bold section labels (**Background** / **Methods** / **Results**
  / **Conclusions**), not on separate lines.
- Discussion opens with a specific sentence carrying the main finding and its number, never "In
  this study, we found that...".
- Limitations as a dedicated subsection of the Discussion (STROBE 19), each bias stated with its
  direction and likely magnitude, closing with the study's strengths.

## Title page (default layout)

Centered bold title (Times New Roman 16), centered italic author line (Times New Roman 12) with
superscript affiliation marks, centered affiliations one per line, then a left-aligned
**Corresponding author:** block that is MANDATORY in every manuscript and never omitted: the label
`Corresponding author:` on its own line, then the name, the department and hospital, the university
with postcode city and country, and the email, each on a separate line. The title page is
single-spaced and compact; the Abstract starts on the next page. The build reproduces this
arrangement (see `docx-clean-build.md`, "Title page").

## Body formatting

Drafts use the house style (Times New Roman 12 pt, double spacing, 2.5 cm margins, justified body,
a page break before each major section; line numbers on by default at the side, for peer review,
off only for a clean reading copy). The final format is the target journal's, applied at manuscript
matching. See `tables-figures-house-style.md` and `docx-clean-build.md`.
