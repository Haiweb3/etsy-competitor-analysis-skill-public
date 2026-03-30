# OpenCLI Workflow

Use this workflow when Etsy pages are accessible in the user's Chrome session.

## 1. Verify the bridge

```bash
opencli doctor
```

Only proceed when the output shows:

- `Daemon: running`
- `Extension: connected`
- `Connectivity: connected`

## 2. Export the page

```bash
opencli web read --url 'https://www.etsy.com/listing/...' -f md --wait 5
```

OpenCLI writes artifacts under `web-articles/<slug>/`, typically:

- `<slug>.md`
- `images/`

This export is a strong source because it preserves page text and image references from the browser session.

## 3. Extract structured fields

Use the bundled script when the exported markdown comes from a listing page:

```bash
python3 scripts/extract_opencli_etsy.py web-articles/<slug>/<slug>.md
```

The script extracts a deterministic subset of public fields such as:

- listing title
- listing URL
- shop name and URL
- current and original price
- discount
- badges
- shipping origin
- delivery range
- favorites
- shop sales
- shop rating and review count
- materials
- personalization support
- image count

## 4. Handle blocks and weak reads

Common Etsy failure modes:

- DataDome or CAPTCHA on detail pages
- search page opens but detail page blocks
- mixed locale or currency views

Fallback order:

1. Retry with OpenCLI while preserving the user's browser session
2. Read the exported markdown if it already exists from a successful run
3. Use search-card fields from category/search pages
4. Ask the user to open the listing manually and solve the challenge if needed

## 5. Reliability notes

- OpenCLI exports are still `Observed` only for what is present in the export.
- Missing sections in the export should become `Unavailable`, not guessed.
- If the export title and `original link` do not perfectly align, keep the artifact but note the mismatch.
