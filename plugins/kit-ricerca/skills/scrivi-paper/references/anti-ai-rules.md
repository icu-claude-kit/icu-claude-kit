# Anti-AI Rules

Canonical anti-AI writing rule for manuscripts produced with this skill. Apply it per section
before delivering any prose. Target density: **fewer than 2.0 AI patterns per 1000 words**.

Enforcement is `scripts/check_ai_patterns.py` in this skill (mandatory and blocking in Phase 8).
It runs three probes (`check_classical_style.py`, `check_emphasis_density.py`,
`check_editorial_impression.py`, all in the same `scripts/` folder) and two extra checks.

The banned-vocabulary list lives in one place: the `BANNED_VOCAB` constant inside
`check_ai_patterns.py`. Do not copy it into other files. The short list below is a reading aid;
if it disagrees with the script, the script wins.

## What the gate does

```bash
python3 <this skill's folder>/scripts/check_ai_patterns.py --manuscript manuscript.md --strict
```

Major findings block the build:

| Verdict | What it finds |
|---|---|
| `EM_DASH_PROSE` | any em dash in prose, threshold zero |
| `BANNED_VOCAB` | AI vocabulary (see below) |
| `SECTION_SYMBOL` | the section sign used as a section marker |
| `INBODY_AI_DISCLOSURE` | an AI-use disclosure inside the manuscript body |

Minor findings print for judgement and do not block: italic density, hedging density, repeated
hedging formulas, prose inside eligibility criteria, inconsistent decimals.

The pipeline never writes an AI disclosure. The author adds it by hand after the final build, in the
format the journal asks for. If the gate runs on a file where the author already added it, the
`INBODY_AI_DISCLOSURE` Major is expected for that section only.

The gate is not a one-time event. Any manual edit after a pass invalidates the verdict: rerun it
from scratch on the final file right before every delivery, submission or definitive DOCX build.

The gate checks surface text only. It does not judge whether a sentence is true, whether a number
comes from executed code, or whether a citation holds. Those are the jobs of `qc_numbers.py`, the
numbers-from-code rule and full-text citation verification.

Bold: the ban applies to decorative emphasis. The structured abstract's inline labels
(**Background**, **Methods** and so on) are structural and stay bold.

## Rule 0: scan before delivering

Before showing any text, scan for the patterns below and fix them in place.

### Banned vocabulary (replace with the plain word)

pivotal, crucial, delve, foster, enhance, showcase, underscore, tapestry, landscape (abstract
sense), highlight (as a closing verb), leverage, evolving, vibrant, robust (as filler), realm,
intricate, nuanced (as filler), pave the way, shed light, navigate (challenges), unpack, deep
dive, game-changer.

### Banned structures

- **Em dash (, or, )** → comma, period, or colon.
- **"Not only X but also Y"** → "X and Y".
- **Forced rule of three** → two items or one direct sentence.
- **Filler openers** ("It is important to note that", "In order to", "Due to the fact that",
  "At its core", "It is worth noting") → delete, state the content.
- **"Additionally" / "Moreover" as a sentence opener** → find the logical link.
- **Closing -ing analysis** ("highlighting the importance of...", "underscoring the role of...")
  → end the sentence at the fact; open a new sentence for the interpretation.
- **Generic positive conclusion** ("The future looks bright", "paves the way") → the specific
  next step, or cut.
- **Copula avoidance** ("serves as", "stands as", "represents a", "boasts") → "is" / "has".
- **Excessive hedging** ("may potentially suggest the possibility") → pick one certainty level
  ("suggests" / "indicates" / "demonstrates").
- **Vague attribution** ("Studies have shown", "Experts argue") → cite the specific study.
- **Citation without author** → "Author et al. [N] reported...".
- **Boldface on random phrases** → remove.
- **Inline-header bullets** (`**Key:** text`) → prose or a plain list.

### Voice and tense (manuscript-wide)

- First person plural for everything: "We aimed", "We included", "We found".
- Past tense for Methods and Results.
- Present tense for Background, Discussion, Conclusions.
- Active voice wherever the passive is avoidable.

## Per-section priority patterns

The patterns most frequent in clinical manuscripts, by section. Hit these first.

| Section | Priority AI patterns |
|---|---|
| Abstract | all (most scrutinized by reviewers) |
| Background | significance inflation, AI vocabulary, filler openers, vague attribution |
| Methods | filler phrases, passive voice |
| Results | closing -ing analysis, evaluative adjectives without numbers, hedging-as-interpretation |
| Discussion | significance inflation, rule of three, generic conclusions, "interestingly/notably" |
| Limitations | hedging, listing without direction/magnitude |
| Conclusions | significance inflation, "further studies are needed" as the final sentence |

## Humanizer scan (parity with `/humanize`)

Em dash → punctuation · AI vocab → plain word · rule of three → two items · copula avoidance →
is/are/has · superficial -ing endings → cut · sycophantic openers → cut · generic conclusions →
specific next step · random boldface → remove · inline-header bullets → prose · filler phrases →
short form · excessive hedging → direct claim.

**Exception:** encyclopedic / technical / legal reference text where neutral register is correct.
Do not inject opinion or first person there.
