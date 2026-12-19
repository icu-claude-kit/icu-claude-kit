---
title: Wiki schema
type: meta
---

# Wiki schema

Folders:

| Folder | Content |
|---|---|
| `concepts/` | one clinical or methodological concept per page, sourced |
| `entities/` | people, institutions, trials, devices |
| `procedures/` | step-by-step how-to pages |
| `summaries/` | summaries of a single source |
| `raw/articles/` | one structured sheet per article read in full text (frontmatter `source_url` with the DOI) |
| `condivisa/` | shared wiki from the kit, read-only |

Page frontmatter: `title`, `type` (concept, entity, procedure, summary), `tags`, `sources`, `confidence` (high, medium, low), `updated`.

A claim in a `concepts/` page cites a `raw/articles/` sheet. A page that was not checked against full text says so at the top.
