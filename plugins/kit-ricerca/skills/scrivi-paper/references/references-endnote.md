# References: RIS exchange format

References move between this skill and any reference manager (EndNote, Zotero, Mendeley) as
**RIS** files. This skill never writes a reference string from memory and never inserts a citation
the user has not verified.

## Drafting

- In-text citations stay **numbered Vancouver** `[N]`, `[N, M]`, `[N-M]` (square brackets, no
  space before). The user's reference manager maps them to the final style in Word.
- Each reference the draft uses accumulates in `03_refs/references.ris`.
- Never invent a "real-looking" reference. If a citation is intended but not yet verified, mark
  it `[N: short-topic]` and resolve it before the build.

## Verification (Phase 8)

**Two distinct checks. Existence is NOT claim-support: both are mandatory.**

1. **Existence + metadata.** Run `/verify-refs`, otherwise check each reference
   by hand on PubMed and CrossRef (DOI, authors, journal, year, pages). Flag AI-hallucinated,
   chimeric or mismatched entries. Any fabricated or mismatched record is a HARD STOP: report it,
   do not build.

2. **Full-text claim support (MANDATORY).** A reference that exists and matches its metadata does
   not necessarily support the claim it is cited for. For every citation backing a specific claim
   (not generic background), retrieve and read the MAIN TEXT and confirm it supports that exact
   claim. Retrieval order: the user's own article library or notes if any, then PMC / open access
   (PubMed full text, publisher open-access page), then bioRxiv/medRxiv preprints, then ask the
   user for paywalled articles (give DOI, PMID, journal). A reference manager library usually holds
   no PDFs, so it cannot return main text; it stays in scope for RIS, citation keys and the
   bibliography only. Check that a publisher page has a real Methods/Results body before treating
   it as full text; never judge support from an abstract. If the full text cannot be found, keep
   the citation but tell the user explicitly ("main text NOT retrieved for [N]"): never imply the
   check happened. For a whole bibliography, batch the paywalled misses into one "not found" list
   and warn up front that it is slower.

3. Write both results to `03_refs/reference_audit.json`: per reference, existence/metadata status
   and per-claim support status (`supported` / `partial` / `not-retrieved`).

## RIS output format

When suggesting or providing references, output RIS wrapped in a fenced ```ris block, and save the
same records to a `.ris` file in the workspace. One record per reference, `TY  - ` to `ER  -`.
Include when available: TY, AU (one per author), TI, JO, VL, IS, SP, EP, PY, DO, AB, KW (one per
keyword), ER. After the block, tell the user to import the file in their reference manager
(EndNote: File > Import > File; Zotero: File > Import; Mendeley: Add files). Missing fields are
flagged, never invented.

Example:

```ris
TY  - JOUR
AU  - Surname, Given Names
TI  - Title of the article
JO  - Journal Name
VL  - 10
IS  - 2
SP  - 100
EP  - 110
PY  - 2023
DO  - 10.1000/example.doi
ER  -
```

## Final manuscript

- Deliver `03_refs/references.ris` for the user to import into their reference manager.
- The user inserts and formats citations in Word through the manager's plugin; the in-text numbers
  are already Vancouver, so the reference list renders from the manager.
- At manuscript matching, the journal's citation style is applied in the manager (the in-text
  markers do not change).
- If a fully built reference list is needed in the DOCX without a reference manager, render
  numbered Vancouver from `references.ris` via pandoc; never hand-type the list.
