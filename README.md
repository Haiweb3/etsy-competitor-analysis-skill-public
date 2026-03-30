# Etsy Competitor Analysis Skill

Evidence-backed Etsy competitor research for shops, listings, keywords, and EHunt-enhanced workflows.

This repository contains a reusable skill for Codex-style agents that need to analyze Etsy competitors without blurring direct Etsy facts, third-party tool estimates, and strategic inference.

## What This Skill Does

- Analyze Etsy shops, listings, and keyword landscapes
- Compare multiple Etsy listings side by side
- Combine Etsy links with EHunt CSV exports, screenshots, or copied tool data
- Export Etsy pages through OpenCLI and extract structured fields from the markdown output
- Package the final report as Desktop Word documents in English and Simplified Chinese
- Produce structured reports that separate:
  - `Observed`
  - `Tool-derived`
  - `Derived`
  - `Inferred`
  - `Unavailable`

## Why This Exists

Etsy research often gets messy for three reasons:

- public listing facts and third-party estimates get mixed together
- pricing is frequently anchored by low entry variants rather than real package prices
- detail pages can be blocked by CAPTCHA, rate limits, or anti-bot systems

This skill is designed to handle those cases explicitly and keep the final analysis defensible.

## Repository Structure

```text
etsy-competitor-analysis/
├── README.md
├── SKILL.md
├── agents/
│   └── openai.yaml
├── references/
│   ├── metric-schema.md
│   ├── opencli-workflow.md
│   └── report-template.md
└── scripts/
    ├── extract_opencli_etsy.py
    └── save_bilingual_report.py
```

## Core Components

- `SKILL.md`
  - Main agent instructions
  - Research modes
  - Evidence rules
  - Etsy vs EHunt priority rules
  - OpenCLI and fallback workflow

- `references/metric-schema.md`
  - Canonical field list for listing, shop, and EHunt-enriched metrics
  - Derived metric rules
  - Conflict handling rules

- `references/report-template.md`
  - Standard output shape for competitor reports

- `references/opencli-workflow.md`
  - Live Etsy capture workflow using OpenCLI
  - Fallback handling for CAPTCHA, DataDome, and weak reads

- `scripts/extract_opencli_etsy.py`
  - Extracts structured public fields from OpenCLI-exported Etsy markdown pages

- `scripts/save_bilingual_report.py`
  - Converts English and Chinese markdown drafts into Desktop `.docx` deliverables
  - Avoids overwriting existing files by adding numeric suffixes

## Prerequisites

For live Etsy page acquisition, this workflow expects:

- Google Chrome
- OpenCLI installed
- OpenCLI Browser Bridge connected

Verify with:

```bash
opencli doctor
```

## Recommended Workflow

1. Export an Etsy page:

```bash
opencli web read --url 'https://www.etsy.com/listing/...' -f md --wait 5
```

2. Extract structured fields:

```bash
python3 scripts/extract_opencli_etsy.py web-articles/<slug>/<slug>.md --pretty
```

3. Use the extracted data plus the metric schema and report template to produce the final competitor analysis in English markdown.

4. Translate the report into Simplified Chinese.

5. Package both reports as Desktop Word files:

```bash
python3 scripts/save_bilingual_report.py \
  --en-input /tmp/report-en.md \
  --zh-input /tmp/report-zh.md \
  --basename etsy-competitor-report-example \
  --output-dir /Users/phn/Desktop
```

## Example Extracted Fields

The extractor currently supports public fields such as:

- listing title and listing URL
- shop name and shop URL
- current price and original price
- discount
- badges
- shipping origin
- delivery estimate
- favorites
- shop sales
- shop rating and review count
- materials
- personalization support
- digital download flag
- image count
- category path
- variant pricing summary

## Evidence Model

Every metric should be classified as one of:

- `Observed`: directly visible on Etsy or in the exported page artifact
- `Tool-derived`: provided by EHunt or another named third-party tool
- `Derived`: transparent calculation from visible values
- `Inferred`: strategic interpretation
- `Unavailable`: not reliably present

This is the main design principle of the skill.

## EHunt Support

EHunt is treated as an optional enrichment layer, not as a replacement for Etsy page facts.

Supported EHunt inputs:

- CSV exports
- screenshots
- copied panels or plain-text metrics

The skill keeps EHunt metrics explicitly marked as `Tool-derived`.

## Current Scope

This version focuses on:

- single listing analysis
- single shop analysis
- multi-listing comparison
- keyword landscape analysis
- OpenCLI-based Etsy acquisition

It does not attempt to claim exact truth for:

- real conversion rate
- exact ad spend
- exact traffic source mix
- exact internal Etsy ranking signals

## Development Notes

Validate the skill after changes:

```bash
python3 /Users/phn/.codex/skills/.system/skill-creator/scripts/quick_validate.py .
```

## License

No license file is included in this repository yet. Add one before publishing publicly outside private collaboration.
