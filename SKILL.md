---
name: etsy-competitor-analysis
description: Evidence-backed competitor research for Etsy shops, listings, and keywords. Use when the user wants to analyze Etsy competitors, compare shops or listings, study pricing, positioning, titles, keywords, reviews, and trust signals, or combine Etsy links with EHunt CSV exports, screenshots, or copied plugin data into a structured report. Triggers include requests like "分析这个 Etsy 店铺", "对比这些 Etsy listing", "做 Etsy 竞品调研", "拆 Etsy 关键词竞争", and "用 EHunt 数据做分析".
---

# Etsy Competitor Analysis

## Overview

Analyze public Etsy pages and optional EHunt artifacts to produce structured competitor reports.
Keep direct observations, tool-derived metrics, calculations, and strategy inferences clearly separated.

## Research Modes

Choose the narrowest mode that matches the user's request.

- `shop-audit`: Analyze one Etsy shop.
- `listing-audit`: Analyze one Etsy listing.
- `comparison`: Compare multiple shops or listings side by side.
- `keyword-landscape`: Study search results for a keyword and summarize the competitive pattern.
- `enhanced-report`: Combine Etsy links with EHunt CSV, screenshots, or pasted EHunt tables.

If the user provides both Etsy links and EHunt data, run `enhanced-report`.

## Inputs

Accept these inputs:

- Etsy shop URLs
- Etsy listing URLs
- Etsy keyword or niche descriptions
- OpenCLI-exported Etsy markdown files
- User goals such as price benchmarking, title teardown, visual style audit, or differentiation
- EHunt CSV exports
- EHunt screenshots
- EHunt metrics copied into plain text or markdown tables

If the sample size is unclear, default to a conservative scope and state it explicitly.

## Evidence Policy

Every metric or conclusion must be labeled with one of these evidence classes:

- `Observed`: Directly visible on the Etsy page or clearly shown in a user-provided artifact.
- `Tool-derived`: Reported by EHunt or another named third-party tool.
- `Derived`: Calculated from observed or tool-derived values.
- `Inferred`: Strategic interpretation or qualitative conclusion.
- `Unavailable`: Not reliably obtainable from the available evidence.

Rules:

- Never present `Tool-derived` metrics as official Etsy truth.
- Never convert estimated sales, traffic, favorites, or keyword difficulty into claims of exact platform truth.
- If Etsy page values conflict with EHunt for a directly visible current field such as price, title, rating, review count, shipping, or badge, report both and note the mismatch.
- Use `Unavailable` instead of guessing.
- Keep the source attached to the metric whenever the origin could be ambiguous.

## Workflow

1. Identify the research mode and the user's decision goal.
2. Normalize the sample set.
3. Read the metric schema in [metric-schema.md](references/metric-schema.md).
4. Prefer the OpenCLI workflow in [opencli-workflow.md](references/opencli-workflow.md) when Etsy pages are being read live.
5. Extract directly visible Etsy data first.
6. Layer in EHunt data if provided.
7. Compute only transparent derived metrics.
8. Build a competitor table before writing narrative conclusions.
9. Draft the English source report in Markdown using [report-template.md](references/report-template.md).
10. Translate the full report into Simplified Chinese without collapsing sections or tables.
11. Separate fact, estimate, and strategy.
12. Save both reports to the Desktop as `.docx` files with `scripts/save_bilingual_report.py`.
13. End with specific recommendations, not generic advice, and confirm the saved file paths.

## Priority Rules

Use this source priority:

1. Etsy page data for current public fields
2. OpenCLI-exported Etsy markdown and images
3. User-provided artifacts that quote or export Etsy or EHunt data
4. EHunt tool data for estimates, trends, tags, keyword metrics, and batch comparisons
5. Derived metrics based on the above
6. Inference last

If a field exists only in EHunt, mark it `Tool-derived`.

## Output Requirements

Always produce:

- An English source report
- A full Simplified Chinese translation of the same report
- A one-line research objective
- A sample list with URLs or artifact names
- A compact competitor table
- A section for pricing and positioning
- A section for titles, keywords, and tags
- A section for visuals and trust signals
- A section for what is working
- A section for what not to copy blindly
- A section for actionable recommendations
- A short note on missing or unreliable fields
- Two Desktop `.docx` deliverables unless the user explicitly requests another format or location
- The final saved file paths

Prefer tables for factual comparisons and prose for strategy.

For the Chinese report:

- Translate the narrative into Simplified Chinese.
- Preserve section order, tables, URLs, prices, and evidence labels.
- Keep evidence tags exactly as `Observed`, `Tool-derived`, `Derived`, `Inferred`, and `Unavailable`.

For file delivery:

- Default output directory: `/Users/phn/Desktop`
- Default basename: `etsy-competitor-report-<topic-or-shop-slug>`
- English file suffix: `-en.docx`
- Chinese file suffix: `-zh-CN.docx`
- Never overwrite an existing Desktop file. Use a numeric suffix when a filename already exists.

## Document Packaging

After the English and Chinese Markdown drafts are ready:

1. Save the English draft to a temporary markdown file.
2. Save the Chinese draft to a temporary markdown file.
3. Run:

```bash
python3 scripts/save_bilingual_report.py \
  --en-input /tmp/report-en.md \
  --zh-input /tmp/report-zh.md \
  --basename etsy-competitor-report-<topic-or-shop-slug> \
  --output-dir /Users/phn/Desktop
```

4. Report the exact output paths back to the user.

Use `--copy-markdown` only when the user also wants the editable Markdown files on the Desktop.

## OpenCLI Workflow

Use OpenCLI as the default live-acquisition path when it is available and connected.

Preferred sequence:

1. Run `opencli doctor` and confirm `Extension: connected`.
2. Export the Etsy page with `opencli web read --url '<etsy-url>' -f md --wait 5`.
3. Read the generated markdown and images from `web-articles/<slug>/`.
4. If a structured extraction is needed, run `scripts/extract_opencli_etsy.py <path/to/export.md>`.

Why this path is preferred:

- It can reuse the browser session.
- It preserves current visible page facts.
- It saves the page as an artifact that can be revisited and cited.
- It often works even when direct browser automation is noisy.

If OpenCLI is not connected, fall back to direct page reading only after stating that the acquisition path is weaker.

## EHunt Handling

Use EHunt as an optional enrichment layer.

Accept:

- CSV exports
- Screenshots of listing, shop, keyword, or batch-analysis panels
- Plain text copied from EHunt

When EHunt is present:

- Cite the artifact type
- Preserve the metric names when possible
- Note when the data may be delayed or estimated
- Do not overwrite direct Etsy page facts with EHunt estimates

## Failure and Fallback Rules

If Etsy blocks direct detail-page automation with CAPTCHA, DataDome, or rate limiting:

1. Try OpenCLI export first.
2. If only search or category pages are readable, extract card-level fields and mark missing detail fields as `Unavailable`.
3. If the user has already opened the listing manually, prefer exported markdown or screenshots from that browser state.
4. Ask the user to solve the challenge manually only when the blocked page is critical and no artifact exists.

Do not silently degrade from listing-detail analysis to search-card analysis without stating the limitation.

## Reference Files

- Use [metric-schema.md](references/metric-schema.md) for field names, evidence tags, and calculation rules.
- Use [report-template.md](references/report-template.md) for final structure.
- Use [opencli-workflow.md](references/opencli-workflow.md) for Etsy page acquisition and fallback handling.
