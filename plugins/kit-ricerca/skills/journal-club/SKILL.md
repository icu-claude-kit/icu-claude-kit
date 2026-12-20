---
name: journal-club
description: >
  Prepare a journal club on a single article (usually an RCT): retrieve the article,
  supplement, protocol, SAP and editorial; file them in the wiki; audit protocol/SAP
  against the article; build a deck (about 17-20 minutes, about 13 slides, no references
  or appendix slides) with timed speaker notes; a review sheet; a notes-free version to
  share. Triggers: journal club, JC, present an article, journal club slides;
  preparare un journal club, presentare un articolo, slide per il journal club;
  préparer un journal club, présenter un article. For non-journal-club talks (courses,
  congresses, grand rounds) use /present-paper if available.
triggers: journal club, JC, presentare articolo, slide journal club, préparer journal club
tools: Read, Write, Edit, Bash, Grep, Glob
model: inherit
---

# Journal club

House-style layer for a single-article journal club. It fixes content, format and workflow.
Talk to the user in the language of their kit (`lang` in `~/.claude/kit/state.json`: `it` or
`fr`). Ask once which language the deck and speaker notes use (the audience's language) and
keep it for the whole job.

Worked example in `assets/build_deck_icraki_example.py` (this skill's folder): a French deck
on one published RCT, with helpers (`_blank`, `text`, `two_col`, `table`, `image_left`,
`note`, `last_note`, `fix_app_xml`). It imports `generate_pptx_templates` (the PPTX template
helpers of `/present-paper`, plugin medsci-presentation) and finds it in the plugin cache by
itself; if that module is not available, build the same layout directly with python-pptx.
Decks need `python-pptx` and `Pillow`: if `import pptx` fails, ask before running
`python3 -m pip install --user python-pptx Pillow`. Use the example as a structure reference,
not as content to copy.

## Where the work lives

The vault path is the `vault` key of `~/.claude/kit/state.json`. If the user has no vault, ask
where to keep the work folder.

- Task note (if the user keeps task notes): `<vault>/Task/_tasks/Journal club <ACRONYM>.md`
  with frontmatter `type: task`, `deadline:` = date of the journal club, `folder:`.
- Folder: `<vault>/Task/Journal club <ACRONYM>/` with `build_deck.py`, `figures/`,
  `<ACRONYM>_journal_club_<YYYY-MM-DD>.pptx` + `.pdf`, `_quick_review.md`, `share/`.
- PDFs: keep one copy in a single article library folder (ask the user where), never scattered
  copies. Name them `<Title> (<ACRONYM> trial) - <Author> et al - <year>.pdf`, then
  `... - Supplementary Appendix - ...`, `... - Protocol and SAP - ...`, editorial
  `<Title> (editorial <ACRONYM>) - <Author> - <year>.pdf`.
- Log every closed step with its date in a `## Log` section of the task note.

## Fixed format (applies unless the user says otherwise)

- Duration about 17-20 minutes, about 13 slides. Defaults: no `References` slide (sources go
  in the footer of each slide); no dedicated discussion slide (discuss on the key-messages
  slide); no dedicated editorial slide (cite its arguments inside the critical appraisal,
  marked "(editorial)"); no appendix slides (a useful results table goes in the results
  section, the rest is dropped). The protocol/SAP audit has no slide of its own: it goes in
  the speaker notes of the critical appraisal slide, ready as an answer.
- Slide 1: original English title of the article; subtitle with acronym, first author,
  journal, year and editorial; line with `Journal club · <date> · <presenter>` (plus
  co-presenter); footer with DOI and trial registration number.
- Titles are assertion sentences, `Section: message` (for example "Primary outcome:
  non-inferiority of IHD is not demonstrated").
- Each speaker note starts with the time `(m:ss)`, written as sentences to say aloud, not
  bullet lists.
- Number format follows the deck language (French: decimal comma, CI as `1,04 à 1,63`, space
  before `%`; Italian: decimal comma; English: decimal point). Article citation in the footer
  of every slide; add `Supplement, Table Sx` when the figure comes from there.
- No em dashes on slides or in notes: use `·`, `:` or a comma.
- Every number is copied from the full text, supplement or editorial, never recomputed. The
  docstring of `build_deck.py` states the sources.

## Skeleton (RCT, about 13 slides)

1. Title (0:30): who proposed the article, local conflicts (colleagues in DSMB, steering
   committee or authors, from the acknowledgements), plan.
2. The question: clinical problem plus prior evidence, including discordant secondary or
   observational analyses cited by the article (full text read, otherwise declare "abstract
   only").
3. Methods: design, hypothesis (superiority/NI with margin), randomization, blinding, primary
   outcome.
4. Population: essential baseline table, n randomized/analyzed.
5. Delivery: what the two arms really received (crossover, dose, adherence; often from the
   supplement).
6. Primary outcome: figure (redrawn from published estimates, for example an NI plot) plus
   numbers.
7. Mortality or second key outcome.
8. Subgroups: forest plot, "same direction / none is powered".
9. Safety or mechanism hint (often post hoc from the supplement; say so).
10. Optional supplementary results slide (table from the supplement) right after the result
    it refers to.
11. Critical appraisal: internal and external validity in two columns, with the editorial's
    arguments cited in the points. A second critical slide only if one dominant problem
    deserves it (for example early stopping); protocol/SAP divergences go in the notes.
12. Key messages: 4 numbered messages, left on screen during the discussion.

Adapt the skeleton to other designs (observational, meta-analysis), keeping about 13 slides
and the sequence question, methods, results, critique with editorial, messages.

## Workflow

### 1. Logistics
- Date, time and co-presenter from the originating message; check the user's calendar for that
  day and the day before (night shifts, on-call).
- With a co-presenter, ask the user how to split the slides before writing them.

### 2. Material (all of it, before the deck)
Article, Supplementary Appendix, protocol and SAP (all published versions), editorial.
Retrieval order: the user's PDF library, then the publisher site through the user's own
institutional access in their real browser (download directly to `~/Downloads`, then move into
the library folder), then ask the user. Browsers often block a second automatic download in a
row: at that point ask the user to download the rest (give title, DOI, page URL). Verify title
and DOI inside each PDF before filing it. SAP as image-only PDF: run OCR, and note in
`_quick_review.md` that the sentences were checked on OCR text.
- Before downloading, search the DOI in `wiki/raw/articles/` and in the library: the article
  may already be ingested.
- Publisher pages behind an institutional proxy often serve supplements from a different
  (cross-origin) host, where in-page `fetch` fails. If that happens, ask the user to download
  them by hand and read the editorial from the HTML page instead of its PDF viewer.
- Protocol and SAP supplements often have non-extractable text (fonts without mapping):
  `ocrmypdf --force-ocr -l eng --sidecar out.txt in.pdf tmp.pdf`.
- In the protocol look for a "Protocol Change Summary" table: that is where outcomes moved from
  primary to secondary show up.

### 3. Ingest in the wiki
One article sheet `wiki/raw/articles/<author-year-slug>.md` for the trial (supplement,
protocol and SAP in the same sheet, separate sections), one for the editorial. Record verified
numbers only, with `source_url` (DOI) and the library file path in the frontmatter. Make sure
each new article sheet is linked from at least one `wiki/concepts/` page, and add a line to
`wiki/log.md`. Never build a sheet from an abstract: if only the abstract was read, say so.

### 4. Critical audit (the added value of a journal club)
Compare article, protocol and SAP version by version and look for:
- analyses or tests added after the start (SAP version date against dates of interim analyses
  and of stopping);
- stopping rules: prespecified or not, frequentist or Bayesian, who decided, DSMB creation date;
- outcomes redefined against the protocol (treatment-based definitions);
- analyzed population (mITT: who is excluded and why);
- composition of composite outcomes (how many events are deaths);
- what is prespecified and what is post hoc, whether CIs are adjusted for multiplicity;
- local conflicts.
Every anomaly goes in a critical appraisal slide and among the discussion questions, phrased as
a transparency question, not an accusation. The full chronology can go in the notes.

Interpretation rules: "non-inferiority not demonstrated" is not superiority of the comparator;
a non-significant subgroup does not prove absence of effect (look at the point estimate and CI,
state the n); a trial stopped early overestimates the size of the effect in both directions.

Non-inferiority trial stopped for harm of the experimental arm: name the harm ("stopped for
excess mortality under the experimental arm"), never "stopped for benefit" of the comparator.

### 5. Deck
- `build_deck.py` in the task folder, starting from `assets/build_deck_icraki_example.py`.
- Figures in `figures/`: redrawn with matplotlib from published estimates when clarity requires
  it (NI plot), otherwise rasterized from the PDF at 2x and cropped. Never TIFF (PowerPoint on
  Mac drops it).
- Render a PDF next to the PPTX.

### 6. QC before handing over
- Read every page of the rendered PDF as PNG (cut-off text, overlaps, legibility).
- PowerPoint-on-Mac checks: no TIFF, no `<a:sp3d>` bevels, and the slide and notes counts in
  `docProps/app.xml` must match the real slides (the example's `fix_app_xml` does this).
- Recheck every number on the slides against the full text and the wiki article sheet: they
  must coincide.
- Add a line `critic_pass: yes · refine_rounds: N` to `_quick_review.md`.

### 7. `_quick_review.md`
Sections, in the language of the user's kit: header (deck, number of slides, update date,
regeneration command) · "Numbers to know by heart" (table Item | Value | Source) · "Traps" ·
"Likely questions and answers" (question in bold, answer in 3-5 lines) · "Not verified" (every
source cited without full text read).

### 8. Edits by the user
If the user announces several edits: do not touch the deck, record them numbered in
`_edits_to_do.md`, regenerate once when they say they are done, then mark "All applied on
<date>".

### 9. After the journal club
- Notes-free version to share: `python3 scripts/strip_notes_for_sharing.py in.pptx share/<name>.pptx`
  (the `scripts/` folder of this skill). Send only on the user's explicit OK, to a recipient the
  user names, attachment only.
- Delete drafts and copies outside the task folder (with the user's OK); the deck stays only in
  the task folder.
- Task note: `status: done`, a status label with date, number of slides and language; last log line.
