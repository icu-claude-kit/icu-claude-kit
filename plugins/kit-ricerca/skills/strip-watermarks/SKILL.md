---
name: strip-watermarks
description: >
  Strip provenance/watermark traces from files the user is about to hand off: AI-tool
  fingerprints and hidden metadata in office documents (docx/pptx/xlsx), PDF /Info +
  XMP metadata, image EXIF/IPTC/XMP/ICC/C2PA (including AI-generation chunks like PNG
  "parameters"), and invisible Unicode watermark characters in text/Markdown/HTML.
  Runs a local Python script, no network calls, no third-party tool execution.
  Triggers: strip watermark, remove watermark, strip metadata, remove AI trace, before sending,
  rimuovi watermark, pulisci metadati, prima di inviare, scrub file,
  supprimer filigrane, nettoyer les métadonnées, avant d'envoyer.
tools: Read, Bash, Glob
model: inherit
---

# Strip Watermarks

General-purpose provenance scrubber for anything the user produces and is about to hand
off: a manuscript DOCX to a co-author, a PDF to a journal, a PNG figure for a deck, a
markdown draft pasted from an LLM session. One script, `scripts/strip_watermarks.py` in
the `scripts/` folder of this skill, dispatches by extension.

Talk to the user in the language of their kit (`lang` in `~/.claude/kit/state.json`: `it` or `fr`).

## When to run this

Proactively, whenever a file is about to leave the local workflow: before emailing a
document, before uploading a figure, before submitting a manuscript attachment, before
sharing a markdown export. Do not wait to be asked. It is the metadata-layer equivalent of
rendering and reading a document before sending it.

If the user's kit also has a blocking submission-build gate for manuscripts (for example the
`scrivi-paper` pipeline's own metadata scrub), that gate is authoritative on a manuscript
build. Use this skill for everything else: drafts, figures, decks, protocols, one-off
documents, and file types such a gate does not touch (images, PDF, plain text).

## Usage

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/strip_watermarks.py" FILE_OR_DIR [FILE_OR_DIR ...]
```

If `CLAUDE_SKILL_DIR` is not set, use the skill base directory shown when the skill loads.

Always run `--report-only` first and show the user what was found before rewriting, unless
they have already asked for the scrub to just happen:

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/strip_watermarks.py" path/to/file.docx --report-only
python3 "${CLAUDE_SKILL_DIR}/scripts/strip_watermarks.py" path/to/file.docx
```

Flags:
- `--recursive`: walk a directory tree instead of its top level only.
- `--strip-review-marks`: also remove comments/tracked-changes from office files (only
  for a final clean copy; never on a document still under active review).
- `--keep-icc`: preserve the image color profile (default drops it; fine for figures,
  worth keeping for color-critical print work).
- `--author "Name"`: identity written back into office core properties when an AI
  string is found there. Default is empty. Ask the user which name to use when the
  report shows an AI string in creator or last-modified-by.

## What it handles, and how

| Type | Extensions | Technique |
|---|---|---|
| Office | docx, pptx, xlsx (+ dotx/potx/xltx) | AI-string scan + scrub of `docProps/core.xml`, `app.xml`, `custom.xml`; drops AI-referencing web-extension (task-pane add-in) parts; comments/tracked-changes reported, removed only with `--strip-review-marks` |
| PDF | pdf | Clears `/Info` dict + XMP metadata stream, structural rebuild via PyMuPDF garbage collection |
| Images | png, jpg/jpeg, tif/tiff, webp, bmp | Full decode and re-encode from raw pixels: drops EXIF/IPTC/XMP/ICC and any PNG tEXt/iTXt/zTXt/eXIf or JPEG APP1/APP2/APP11/APP13 (C2PA/JUMBF) segment, because none of it survives a pixel-only round-trip. Multi-frame images are skipped and flagged, not touched. |
| Text | md, txt, html, htm, csv, json | Strips invisible Unicode watermark ranges (zero-width chars, bidi overrides, the Unicode Tag block U+E0000 to E007F used for ASCII-mirroring steganography, variation selectors, Mongolian vowel separator, noncharacters) and normalizes exotic space characters to a plain space |

## Coverage holes found in real use

A scan that only walks the XML parts of `.docx` misses, in order of how often it bites:
legacy binary `.doc` files in the same package; `.xlsx` cells beyond the first rows of each
sheet; PDF `/Info` `Producer` and `Creator` strings. An em dash can also slip through when it
is encoded as the XML entity `&#8212;` instead of a literal character. Two rules follow: scan
every format actually present in the package, not just `.docx`; and search each pattern in its
encoded forms too, not only in literal text.

## A package can pass the AI-string scan and still carry foreign traces

The scan looks for AI-tool strings. Other leftovers are not AI strings but identify the file as
derived from someone else's document: a `dc:title` inherited from a paper on another topic
(also repeated in `TitlesOfParts` of `app.xml`), a `<Template>` path holding a third party's
user directory, `dc:creator` or `dc:description` set by a document-generation library, a
`custom.xml` with `_AuthorEmail` fields from a journal template, and a `docProps/thumbnail.*`
preview frozen on an older version (or a version for another journal).

Rule: on a package going to a journal or a collaborator, besides the AI strings always check
`dc:title`, `dc:creator`, `cp:lastModifiedBy`, `dc:description`, `TitlesOfParts`, `Template`,
`Company`, `Manager`, `docProps/custom.xml` and `docProps/thumbnail.*`, and ask whether each
value belongs to this document. To look at a thumbnail, extract it and render it as PNG.

`scripts/scrub_docprops.py` in this skill's folder handles these fields for `.docx` files. It
rewrites only the `docProps/` parts and copies every other zip entry unchanged:

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/scrub_docprops.py" file.docx --author "Name Surname"
```

After rewriting a zip, always validate: `unzip -t`, open it with python-docx, and render to PDF
with a page count. A badly recompressed DOCX opens in Word as "unreadable content".

## A read-only check must not rewrite the artifact it inspects

Inspecting the EXIF-like tags of a TIFF once altered its dpi (300 to 1) and compression (LZW
to raw) as a side effect of the scan. Open images in a mode that does not allow implicit
rewriting, and when a pass must rewrite, compare the output with the original on dpi, color
mode, compression and channel count before declaring it clean.

## Out of scope: report, do not fix

Statistical token-sampling watermarks baked into generated prose (SynthID-Text or KGW-style
schemes, where the mark is the word choice itself; removing it means rewriting the text, which
this tool does not do) and pixel-domain image watermarks baked into the visual content. If
either is suspected, say so explicitly rather than claiming the file is clean.

## Provenance of the technique list

The Unicode ranges and metadata fields were identified by reading the READMEs of several
public watermark-remover projects (not by running them), then reimplemented with trusted
libraries (Pillow, PyMuPDF, stdlib zipfile/re). No third-party watermark-remover code runs in
this pipeline.

`mat2` (Homebrew, `brew install mat2`) is a mature, audited metadata anonymisation toolkit
for formats this script does not cover (odt, mp3, epub and similar). It is not installed by default.
