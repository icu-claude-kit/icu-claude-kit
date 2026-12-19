---
taskId: report-letteratura
title_it: Report settimanale di letteratura
title_fr: Veille bibliographique hebdomadaire
description: Weekly PubMed literature report on the user's ICU topics, saved in the vault
cronExpression: "0 7 * * 6"
---

Weekly literature report. Topics: {{TOPICS}}. Write the report in {{LANG}} (it = Italian, fr = French); article titles stay in their original language.

1. With the PubMed tools, search articles published in the last 7 days on each topic. Keep randomized trials, prospective and large retrospective studies, systematic reviews, guidelines, and editorials in major journals (NEJM, JAMA, Lancet, BMJ, Intensive Care Medicine, Critical Care Medicine, Critical Care, AJRCCM, Chest, Annals of Intensive Care).
2. For each kept article: full reference, PMID, DOI, design, population size, main result with the numbers as reported in the abstract, and one line on clinical relevance. Never invent a number: if the abstract does not give it, write "non riportato" (it) or "non rapporté" (fr).
3. Group by topic, most relevant first, at most 15 articles in total.
4. Save as `{{VAULT}}/Report letteratura/<YYYY-MM-DD>.md` (create the folder if missing).
5. Reply with 3 lines: number of articles, the single most relevant one, the file path.
