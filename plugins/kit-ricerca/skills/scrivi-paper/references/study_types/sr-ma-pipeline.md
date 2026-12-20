# SR / MA pipeline: the scrivi-paper branch for systematic reviews and meta-analyses

Loaded at Phase 0 together with `prisma-systematic-review.md` (the reporting map) when the study
type is "Systematic review / meta-analysis". This file re-maps the scrivi-paper phases onto the
`/meta-analysis` skill and adds gates that a real systematic review showed to be missing. Procedural detail (eligibility codebook, dispatch template, single-read
cache, one-estimate rule, amendment procedure, token rules) lives in `/meta-analysis`; nothing
here duplicates it. 

## Why a separate branch

scrivi-paper assumes a raw dataset exists: Phase 1 profiles it and freezes a SAP, Phase 2 runs
the analysis. In a review the dataset is manufactured by the review process, and the decisions
that define the analysis (eligibility codes, one estimate per study, unit of analysis, included =
PICOS or = analysed, RQ → model → minimum k) get taken during extraction unless they are frozen
before it. In a real review every late decision cost a retroactive audit over all
decisions, a full recompute and a manuscript rewrite, with repeated re-freezes of the headline numbers
and a large drop in included studies.

## Phase map

| scrivi-paper phase | SR/MA equivalent | Where the procedure lives | Gate to pass |
|---|---|---|---|
| 0 Setup | workspace below; PROSPERO registered, or the deferral logged with a date | this file | workspace folder exists |
| 1 SAP co-design | **Rulebook freeze**: codebook piloted on 50 full texts, included-policy, one-estimate rule, RQ → model → k map, typed English schema | `/meta-analysis` Phase 1.7 | the user signs `00_CRITERIA.yaml` |
| 2 Execute | corpus → zero-LLM pre-filters → screening → one typed pass per study (eligibility + extraction + RoB signalling) → synthesis | `/meta-analysis` Phases 2-6 | ID reconciliation green at every stage; `FINAL_POOL_LOCK.yaml` written |
| 3 Outline | as scrivi-paper | scrivi-paper | after the pool lock |
| 4-7 Drafting | Methods from the rulebook and protocol; Results from the synthesis CSVs and the lock; never from the work diary | scrivi-paper | **no Results/Discussion text before the pool lock** |
| 8 QC | scrivi-paper Phase 8 + the SR gates below | both | all gates green |

## Workspace (inside the paper's folder)

`00_PROTOCOL.md` (with its dated amendment log), `00_CRITERIA.yaml` (codebook, included-policy,
one-estimate rule, RQ → model map), `01_corpus/` (search exports, dedup, the ID master table),
`02_screening/` (per-chunk decision files, manifests, batch prompts), `03_extraction/` (typed
MASTER JSON, one row per study), `04_rob/`, `05_synthesis/` (scripts, datasets, dated logs,
backups, pool lock), `fulltext_cache/` (text extracted once per included article),
`03_refs/references.ris`, `qc/`, `manuscript.md`, `submission/`. Original PDFs go to one
full-text folder chosen by the user (for example on Drive; the `drive` key of `~/.claude/kit/state.json`), never surrogates. That folder is the only full-text library: no PDF copies elsewhere (an index CSV
with screening_id, file path and sha256 instead), and `/meta-analysis` `scripts/check_fulltext_coverage.py`
must exit 0 before extraction/RoB agents run and before synthesis (in one review, 111 of 271 RoB
judgements had been made without the full text that was already available).

## Session state (token rule)

`RESUME_HERE.md` is the state file: current counts, open decisions, the exact next action, at
most ~3 KB. The diary (what happened, wave by wave) goes to `LOG.md`, append-only, never loaded
on resume. In one review the resume note grew to 219 KB and was re-read at every resume
and after every context compaction. Batch prompts and inputs stay in the task folder, not `/tmp`.
Update `RESUME_HERE.md` before closing any session that touched the workspace, and check at session start that it is not stale or oversize. The same rule covers any artifact a later
script depends on (e.g. a `translation_map.json` from an LLM language-fix pass): save it in the
task folder next to the script that produces and consumes it, never in the session scratchpad,
so the next build can still find it.

## Amendments after the freeze

Any criterion or selection-rule change after the rulebook sign-off follows the post-freeze
amendment procedure in `/meta-analysis` (dated note, retroactive audit script over every stage,
ID reconciliation, full recompute chain, new pool lock, manuscript touched once, after the lock).
Presentation follows the house-style rule "the manuscript is the clean final protocol, never the
work diary" (SKILL.md, House Style): criteria written as primary, PRISMA with standard nodes only,
PROSPERO filed or updated with the final criteria.

## Phase 8 SR gates (added to the scrivi-paper Phase 8 list)

- Every k, N and proportion in the text carries an ID receipt in `qc/` (which studies).
- `prisma_5way_consistency.py` green (abstract / text / Figure 1 / supplement / CSV).
- Language check on every supplement field (English only; 387 Italian cells were found in
  one review's Table S1).
- Author names scanned against the included studies (two included papers had the review lead as
  co-author: declared in Declarations, not discovered at submission).
- PROSPERO record and manuscript eligibility criteria identical.
- Methodological and software citations verified on full text (PRISMA, the RoB tools, the pooling
  method, the R packages); keep their full texts in the same full-text folder (see `/meta-analysis` Phase 5).
- **Reporting checklists, item by item, before the DOCX**: run `/check-reporting` with PRISMA 2020
  and, when the review has a diagnostic-accuracy component, PRISMA-DTA (and MOOSE when the pool is
  observational). It writes `qc/reporting_checklist_<guideline>.md` (report + JSON) and the two
  submission files `qc/PRISMA_2020_checklist_submission.md` / `qc/PRISMA_DTA_checklist_submission.md`
  (page numbers filled last, after the final rebuild). Not a formality: in one review the first run scored 24/42 PRISMA 2020 and 13/27 PRISMA-DTA, because the supplement
  package had never been assembled. The supplement an SR/MA ships with is fixed, and every piece has
  a source file in the workspace, so build it before the checklist, not after the reviewer asks:
  Appendix with every search strategy; excluded studies with reasons (item 16b); Table S1 with a
  PMID/DOI column and a supplementary reference list of the included studies (item 17); per-study
  risk of bias per domain, robvis traffic light (item 18); per-study inputs of every synthesis,
  including the 2×2 tables with CIs for a DTA component (items 19 / DTA-20); GRADE
  summary-of-findings (items 15/22); reporting-bias test for every synthesis with k ≥ 10, Deeks'
  test for DTA (items 21 / DTA-15). The Declarations name the checklist files and the repository.
  `/meta-analysis` keeps the S1-S8 package template (`templates/supplementary_8file_checklist.md`).
- **Two reproducibility traps found while assembling that package.** (1) The RoB tool of a study
  comes from the assessor's controlled field (`rob_tool_bucket`), never from a substring search on the free-text
  `rob_tool_used`, which also records the superseded tool ("NIH-BA (corrected from QUADAS-2)"): 11 studies were
  counted under the wrong tool in the text, Figure 2 and Table S1 until the fix. (2) Every Figure 1 exclusion
  bucket, not only the totals, must be produced by a script that assigns a category to each record (S3 tables
  + `qc/supplement_exclusion_reconciliation_<date>.md`); a hand tally in a worklog is not an audit trail.
  Mechanism: the supplement builder owns a `FIG1_MAP` (fine category → Figure 1 bucket) applied
  with `--merge-reasons`, asserts that each bucket equals the sum of its fine categories, carries a bucket
  column in the S3 tables, and renders Figure 1 from that same count. Keep the figure to a few buckets and
  push the fine detail to the supplement; never let a yaml tally and a generated table drift apart. Also:
  robvis 0.3.1 misrenders traffic lights under ggplot2 4.x (blank PNG with `quiet=TRUE`, garbled labels without):
  draw them in ggplot2 (write one reusable `make_rob_traffic_lights.R` and keep it in the workspace).
- **The supplement build reads figures from a static copy directory, not the source.** Before rendering
  the supplement package, sync source figures to the copy the build reads from (or point the build at the
  source directly), and diff source vs. copy by checksum first: a build that reads a stale copy silently
  ships an outdated Figure 1 or traffic-light plot while the source directory already holds the fix.
