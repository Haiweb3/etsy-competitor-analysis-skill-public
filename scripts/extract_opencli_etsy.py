#!/usr/bin/env python3
"""Extract structured public Etsy fields from an OpenCLI markdown export."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from urllib.parse import urlparse, urlunparse


def clean_url(url: str) -> str:
    parsed = urlparse(url)
    return urlunparse((parsed.scheme, parsed.netloc, parsed.path, "", "", ""))


def first_match(text: str, pattern: str, flags: int = 0) -> str | None:
    match = re.search(pattern, text, flags)
    return match.group(1).strip() if match else None


def first_groups(text: str, pattern: str, flags: int = 0) -> tuple[str, ...] | None:
    match = re.search(pattern, text, flags)
    if not match:
        return None
    return tuple(group.strip() for group in match.groups())


def evidence(value: object, label: str = "Observed") -> dict[str, object]:
    if value in (None, "", [], {}):
        return {"value": None, "evidence": "Unavailable"}
    return {"value": value, "evidence": label}


def parse_breadcrumbs(text: str) -> list[str]:
    crumbs: list[str] = []
    for line in text.splitlines():
        line = line.strip()
        if not line.startswith("-   ["):
            continue
        m = re.match(r"-\s+\[(.+?)\]\(https://www\.etsy\.com/", line)
        if m:
            crumbs.append(m.group(1))
        elif crumbs:
            break
    return crumbs


def parse_option_block(text: str, heading: str) -> str | None:
    pattern = rf"{re.escape(heading)}\n\n(.*?)\n\nPlease select an option"
    return first_match(text, pattern, re.S)


def parse_markdown(md_path: Path) -> dict[str, object]:
    text = md_path.read_text(encoding="utf-8")

    listing_url = first_match(
        text,
        r"(https://www\.etsy\.com/(?:[a-z]{2}/)?listing/\d+/[^\s)?#]+)",
    )
    if listing_url:
        listing_url = clean_url(listing_url)

    shop = first_groups(
        text,
        r"\[([^\]]+)\]\((https://www\.etsy\.com/shop/[^\s)]+)\)",
    )
    shop_name = shop[0] if shop else None
    shop_url = clean_url(shop[1]) if shop else None

    shop_rating = None
    shop_review_count = None
    rating_groups = first_groups(
        text,
        r"We calculate this number.*?(\d+(?:\.\d+)?) \(([\d.,]+k?)\)",
        re.S,
    )
    if rating_groups:
        shop_rating, shop_review_count = rating_groups

    current_price = first_match(text, r"NowPrice:\s*([^\n]+)")
    if current_price is None:
        current_price = first_match(text, r"Price:\s*([^\n]+)")
    original_price = first_match(text, r"Original Price:\s*([^\n]+)")
    discount = first_match(text, r"\n(\d+% off)\n")
    demand_note = first_match(text, r"(In demand\.[^\n]+)")
    delivery_range = first_match(text, r"Arrives soon! Get it by\s*\n\s*([^\n]+)", re.S)
    shipping_origin = first_match(text, r"Ships from:\s*\*\*([^*]+)\*\*")
    materials = first_match(text, r"-\s+Materials:\s*([^\n]+)")
    shop_sales = first_match(text, r"\b([\d.,]+k?) sales\b")
    favorites = first_match(text, r"\[([\d,]+) favorites\]")
    digital_download = "Digital download" in text or "Instant Download" in text

    title = first_match(text, r"^#\s+(.+)$", re.M)
    listing_rating = first_match(text, r"\[(\d+(?:\.\d+)?) out of 5 stars\]\(#reviews\)")
    image_count = len(set(re.findall(r"images/img_\d+\.(?:jpg|png|jpeg|webp)", text)))
    breadcrumbs = parse_breadcrumbs(text)
    number_options = parse_option_block(text, "NUMBER OF INVITATIONS")
    bundle_options = parse_option_block(text, "O P T I O N S")

    badges = []
    for badge in ("Bestseller", "Star Seller"):
        if badge in text:
            badges.append(badge)

    data = {
        "artifact": str(md_path),
        "listing_title": evidence(title),
        "listing_url": evidence(listing_url),
        "shop_name": evidence(shop_name),
        "shop_url": evidence(shop_url),
        "current_price": evidence(current_price),
        "original_price": evidence(original_price),
        "discount": evidence(discount, "Derived" if discount else "Observed"),
        "listing_badges": evidence(badges),
        "in_demand_note": evidence(demand_note),
        "listing_rating": evidence(listing_rating),
        "estimated_delivery": evidence(delivery_range),
        "shipping_origin": evidence(shipping_origin),
        "free_shipping": evidence("Free shipping" in text),
        "digital_download": evidence(digital_download),
        "materials_or_attributes": evidence(materials),
        "personalization_enabled": evidence("Add personalization" in text or "Custom and personalized orders" in text),
        "shop_rating": evidence(shop_rating),
        "shop_review_count": evidence(shop_review_count),
        "shop_total_sales": evidence(shop_sales),
        "favorite_count": evidence(favorites),
        "image_count": evidence(image_count),
        "category_path": evidence(breadcrumbs),
        "variant_pricing_summary": evidence(
            {
                "number_of_invitations": number_options,
                "bundle_options": bundle_options,
            }
        ),
    }
    return data


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("markdown", help="Path to the OpenCLI-exported Etsy markdown file")
    parser.add_argument("--pretty", action="store_true", help="Pretty-print JSON output")
    args = parser.parse_args()

    md_path = Path(args.markdown).expanduser().resolve()
    if not md_path.exists():
        raise SystemExit(f"Markdown file not found: {md_path}")

    data = parse_markdown(md_path)
    if args.pretty:
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        print(json.dumps(data, ensure_ascii=False))


if __name__ == "__main__":
    main()
