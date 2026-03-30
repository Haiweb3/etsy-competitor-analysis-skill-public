# Metric Schema

## Evidence Labels

- `Observed`: Visible on Etsy or explicitly shown in a user-provided artifact
- `Tool-derived`: Produced by EHunt or another named third-party tool
- `Derived`: Transparent calculation from observed or tool-derived values
- `Inferred`: Strategic interpretation
- `Unavailable`: Not reliably available from the current evidence

## Input Modes

- `shop-url`
- `listing-url`
- `keyword-search`
- `etsy-plus-ehunt`

## Shop Fields

Use when the sample is a shop page or when a listing clearly exposes shop-level data.

| Field | Typical Evidence |
| --- | --- |
| `shop_name` | Observed |
| `shop_url` | Observed |
| `shop_location` | Observed |
| `shop_rating` | Observed |
| `shop_review_count` | Observed |
| `shop_total_sales` | Observed if shown, otherwise Unavailable |
| `active_listing_count` | Observed if shown, otherwise Unavailable |
| `shop_badges` | Observed |
| `shop_age` | Observed or Derived |
| `shop_positioning_summary` | Inferred |

## Listing Fields

Use for each listing row in the comparison table.

| Field | Typical Evidence |
| --- | --- |
| `listing_title` | Observed |
| `listing_url` | Observed |
| `shop_name` | Observed |
| `current_price` | Observed |
| `price_anchor_note` | Observed if the page uses a `from` or `+` price |
| `original_price` | Observed |
| `currency` | Observed |
| `discount_rate` | Derived |
| `variant_pricing_summary` | Observed or Derived |
| `digital_download` | Observed |
| `shipping_price` | Observed |
| `all_in_price` | Derived |
| `estimated_delivery` | Observed |
| `shipping_origin` | Observed |
| `free_shipping` | Observed |
| `listing_rating` | Observed |
| `listing_review_count` | Observed |
| `image_count` | Observed |
| `variant_count` | Observed if shown |
| `personalization_enabled` | Observed if shown |
| `materials_or_attributes` | Observed if shown |
| `category_path` | Observed if shown |
| `listing_badges` | Observed |
| `in_demand_note` | Observed if shown |
| `favorite_count` | Observed if shown |
| `visual_style_summary` | Inferred |
| `title_pattern_summary` | Derived or Inferred |
| `trust_signal_summary` | Derived or Inferred |

## EHunt-Enriched Fields

Keep these fields separate from native Etsy fields.

| Field | Typical Evidence |
| --- | --- |
| `ehunt_estimated_sales` | Tool-derived |
| `ehunt_7d_sales` | Tool-derived |
| `ehunt_favorites` | Tool-derived |
| `ehunt_listing_age` | Tool-derived |
| `ehunt_keyword_volume` | Tool-derived |
| `ehunt_keyword_competition` | Tool-derived |
| `ehunt_tag_metrics` | Tool-derived |
| `ehunt_shop_weekly_sales` | Tool-derived |
| `ehunt_history_notes` | Tool-derived |

## Derived Metrics

Only calculate metrics that can be explained in one line.

- `discount_rate = (original_price - current_price) / original_price`
- `all_in_price = current_price + shipping_price`
- `price_anchor_note`: explain when the displayed price is a floor price, `from` price, or range entry point
- `price_band`: low, mid, high relative to the current sample
- `rating_strength`: simple qualitative bucketing from rating plus review count
- `review_density`: relative review concentration within the sample, not a sales proxy

If the page uses large quantity or bundle selectors, do not collapse them into a single assumed selling price. Keep the visible price floor separate from the package matrix.

Do not invent formulas for demand, conversion, margin, or real revenue unless the user explicitly provides the needed inputs.

## Fields That Must Not Be Claimed As Exact Platform Truth

- Exact sales velocity
- Conversion rate
- Ad spend
- Profit margin
- Etsy internal ranking signals
- Exact traffic sources

If any of these appear in EHunt or another tool, keep them `Tool-derived`.

## Conflict Rule

If Etsy and EHunt disagree on a field that Etsy currently shows directly:

1. Keep the Etsy value as the current public fact
2. Show the EHunt value separately
3. Add a short mismatch note
