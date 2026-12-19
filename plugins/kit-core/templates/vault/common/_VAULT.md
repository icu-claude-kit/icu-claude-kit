---
title: _VAULT, map for Claude
type: meta
---

# _VAULT: map for Claude

Read this file first to orient yourself in the vault. Folder names and field values are fixed (they are shared with the kit skills): do not translate or rename them.

## Layout

| Path | What it is |
|---|---|
| `Dashboard.md` | start page, embeds the task views of `Dashboard.base` |
| `Task/_tasks/*.md` | one note per project or task: the single source of its state |
| `Task/<name>/` | working material of a task (drafts, data, documents) |
| `wiki/` | personal knowledge base; schema in `wiki/SCHEMA.md` |
| `wiki/condivisa/` | shared medical wiki delivered by kit updates: read-only, never edit |
| `Protocolli/` | short bedside clinical sheets; index in `Protocolli/index.md` |
| `Sistema/` | infrastructure notes about the vault itself |

## Task note schema (`Task/_tasks/<Name>.md`)

```yaml
type: task
category: "<Paper scientifici | Ricerca e studi | Procedure cliniche | Carriera e dottorato | Formazione e strumenti | Organizzazione | Personale | Viaggi ed eventi>"
cat_order: <1..8 in the order above>
status: <da-fare | in-corso | in-attesa | completato>
status_order: <da-fare=1, in-corso=2, in-attesa=3, completato=9>
status_label: "<one short sentence on where it stands>"
tags: [<2-4 tags>]          # optional
folder: "Task/<folder>"      # optional
deadline: YYYY-MM-DD         # optional
```

Body: H1 title, the status label, optional `## Materiale` with `[[links]]`, then a dated log of what changed.

## Rules
- One fact, one home: other notes link to it.
- No identifiable patient data anywhere in the vault.
- When a task ends, set `status: completato`; do not delete the note.
