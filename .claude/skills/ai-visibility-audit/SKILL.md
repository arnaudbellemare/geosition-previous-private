---
name: ai-visibility-audit
description: Baseline audit of how visible a brand is inside AI answers (ChatGPT, Claude, Perplexity, Gemini). Builds a buyer-query prompt panel, runs the GEOSITION audit + benchmark pipeline, and scores mention rate vs competitors. Use as the first step before any GEO work, for quarterly re-runs, or when asked "how visible are we in AI answers".
---

# AI Visibility Audit

Measures whether AI assistants recommend the client's brand when buyers ask category questions, using the `geo` CLI as the data engine instead of manual copy-paste.

## Inputs

Ask for (or infer from repo context): brand + site URL, category, top 3 competitors, target buyer, locale. Default client context: Gestion Velora (property management, Montreal, bilingual fr/en — competitors seen in past runs: SolutionCondo, Cogeim, Gestion Immobilière Montréal, Rentalys; see `rivalry-vs-*.md` files at repo root).

## Workflow

### 1. Technical baseline

```bash
geo audit --url https://CLIENT-SITE.com --format json --output audit-$(date +%F).json
```

Score bands: 0–35 critical · 36–67 foundation · 68–85 good · 86–100 excellent.

### 2. Build the prompt panel

Generate 30–50 buyer queries across four types, in both languages when locale is fr/en:

- **Category**: "best property management company in Montreal", "meilleure compagnie de gestion immobilière à Montréal"
- **Comparison**: "[brand] vs [competitor]"
- **Best-X-for-Y**: "best condo manager for small syndicates"
- **Problem**: "my condo board needs help with maintenance contracts"

Save the panel twice: human-readable `runs/prompt-panel-<client>-<date>.md` and a prompt-set JSON `runs/prompt-panel-<client>.json` (the format `geo benchmark collect` expects via `--prompts-file`). Re-runs use the identical set.

### 3. Collect and score AI answers

End-to-end (collect → canonical answers.json → benchmark run):

```bash
geo benchmark collect pipeline CLIENT-SITE.com --prompts-file runs/prompt-panel-CLIENT.json --provider perplexity --competitor COMPETITOR.com
```

Providers: `perplexity`, `gemini_grounding`, `google_ai`, `chatgpt`, `brightdata`, `manual` (manual takes `--manual-file answers.json` for pasted answers). Or stage-by-stage:

```bash
geo benchmark collect run CLIENT-SITE.com --prompts-file runs/prompt-panel-CLIENT.json --provider manual --manual-file pasted-answers.json --output answers-canonical.json
geo benchmark run CLIENT-SITE.com --answers-file answers-canonical.json --competitor COMPETITOR.com
geo benchmark report --run-id RUN_ID --format html --output benchmark-CLIENT-$(date +%F).html
```

(`geo benchmark history CLIENT-SITE.com` lists past run IDs.)

Archive every raw answer so trends are diffable later:

```bash
geo snapshots --query "QUERY" --provider Perplexity --answer-file answer.txt
```

### 4. Competitor gap

```bash
geo rivalry --url https://CLIENT-SITE.com --vs https://COMPETITOR.com --vertical real-estate-proptech --market-locale en-fr --save-history --output rivalry-vs-NAME.md
```

### 5. Deliverables

Produce a visibility scorecard markdown at repo root (`<client>-visibility-<date>.md`):

- Mention rate, average position, sentiment per assistant
- Competitor citation map — which source URLs drive their mentions
- Prioritized fix list ranked by (citation impact × attainability), each item mapped to a `geo` command (`geo fix`, `geo schema`, `geo llms`) or to the citation-gap-finder skill

## Rules

- Always run `geo audit` before the prompt panel — the technical score contextualizes visibility gaps.
- Re-runs must reuse the saved prompt panel verbatim; never regenerate a fresh panel for a trend comparison.
- Bilingual markets: score fr and en answers separately — AI visibility often diverges by language.
