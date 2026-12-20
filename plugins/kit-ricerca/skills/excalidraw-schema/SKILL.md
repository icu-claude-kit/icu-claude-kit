---
name: excalidraw-schema
description: >
  Generate a DRAFT conceptual schema as an .excalidraw file (opens in Obsidian with the
  Excalidraw plugin) from a text description: pathophysiology cascades, study flow
  diagrams, mechanism maps, procedure diagrams. It is a starting point for thinking and
  for the wiki, NOT the final figure of a paper. Triggers: schema, conceptual diagram,
  figure draft, mechanism map, study flow sketch, excalidraw; schema concettuale, bozza di
  figura, mappa di meccanismo, diagramma di flusso dello studio; schéma conceptuel,
  brouillon de figure, carte de mécanisme, diagramme de flux de l'étude. Always point to
  make-figures / matplotlib for the publication-grade version.
---

# excalidraw-schema

Produces a quick visual draft in `.excalidraw` format from a description in words. It is
for thinking a schema through and filing it in the vault, not for handing it to a journal.

Talk to the user in the language of their kit (`lang` in `~/.claude/kit/state.json`: `it` or `fr`).

## Boundary (always respect)

- Output is a conceptual draft with Excalidraw's hand-drawn look. Good for the vault, for
  aligning co-authors, for fixing the structure of a figure before drawing it properly.
- It is NOT the manuscript figure. Journals want clean vector lines. The final version is
  made with the `make-figures` skill or with matplotlib (for data plots). This skill only
  prepares the conceptual skeleton.
- Close every answer by naming the finalization step: for the submission figure, use
  `/make-figures` or matplotlib.

## When it applies

Mechanism/pathophysiology schema, study flow diagram (enrollment, exclusions), diagram of a
clinical procedure before writing it in prose, concept map for a wiki page. Not for data
figures (use matplotlib) and not for final figures.

## How to generate

1. State the logical structure in one line (linear chain? two branches converging? tree?
   grid?) and the semantic color code.
2. Write a one-off script that imports `excalidraw_lib` (the file `excalidraw_lib.py` in this
   skill's folder; Claude sees the skill base directory when the skill loads) and composes
   boxes and arrows. Keep boxes sparse: short subtitles, detail goes in the prose of the
   answer, not inside the boxes.
3. Save the `.excalidraw` in the relevant project folder inside the user's Obsidian vault,
   not in a scratch folder, so it opens straight in Obsidian. Read the vault path from
   `~/.claude/kit/state.json` (key `vault`). If the key is missing or empty, ask the user
   where to save.
4. Show an inline preview (SVG widget) if visual confirmation helps, then link the file and
   name the handoff to `make-figures`.

## Library

`excalidraw_lib.py` exposes `Doc` with `.rect()`, `.ellipse()`, `.arrow()`, `.save()`.
Arrows bind to box ids, so they stay attached when the user moves boxes in Obsidian. Soft
palette: `#a5d8ff` blue, `#b2f2bb` green, `#ffc9c9` red, `#ffec99` yellow, `#d0bfff` purple.

Minimal example (`SKILL_DIR` is this skill's base directory, `VAULT` the `vault` value from
`state.json`):

```python
import json, os, sys
sys.path.insert(0, SKILL_DIR)
from excalidraw_lib import Doc

VAULT = json.load(open(os.path.expanduser("~/.claude/kit/state.json")))["vault"]

d = Doc()
a = d.rect(100, 100, 260, 70, "Exposure", bg="#a5d8ff")
b = d.rect(100, 220, 260, 70, "Mechanism", bg="#ffec99")
c = d.rect(100, 340, 260, 70, "Outcome", bg="#ffc9c9")
d.arrow(a, b); d.arrow(b, c)
d.save(os.path.join(VAULT, "<project folder>", "schema.excalidraw"))
```

## Inherited rules

Create the draft where the active work happens (the project folder), do not duplicate it
elsewhere, and never present the draft as a final figure.
