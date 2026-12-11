#!/usr/bin/env python3
"""
Zero-dependency Python 3 pre-audit helper for WooCommerce and Shopify product CSV exports.

Runs 100% locally (never uploads supplier COGS or SKU data anywhere). Inspects CSV headers,
detects platform format (WooCommerce / Shopify / Etsy / DutyMeter), and flags missing HS codes,
missing supplier COGS, missing Country of Origin, invalid prices, and Japan 10,000 JPY
duty-free excluded HS chapters (HS 61, 4202, 6403, 6404) before running bulk landed-cost
simulations in browser RAM at https://dutymeter.com/bulk-csv/.

Usage:
    python3 snippets/woocommerce-csv-audit-helper.py templates/shopify-products-landed-cost-sample.csv
    python3 snippets/woocommerce-csv-audit-helper.py path/to/wc-product-export.csv --json
    python3 snippets/woocommerce-csv-audit-helper.py path/to/catalog.csv --strict
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

SKU_ALIASES = (
    "sku",
    "variant_sku",
    "product_sku",
    "item_sku",
    "handle",
    "id",
)

PRICE_ALIASES = (
    "item_price",
    "price",
    "unit_price",
    "variant_price",
    "regular_price",
    "sale_price",
)

COGS_ALIASES = (
    "unit_cogs",
    "cogs",
    "cost_per_item",
    "variant_cost",
    "unit_cost",
    "cost",
    "wholesale_cost",
    "meta_wc_cog_cost",
    "meta_alg_wc_cog_cost",
    "meta_cost_of_goods",
)

HS_ALIASES = (
    "hs_code",
    "hs",
    "hs_harmonized_system_code",
    "harmonized_system_code",
    "hts_code",
    "tariff_code",
    "commodity_code",
    "meta_hs_code",
    "meta_wcpdf_hs_code",
    "meta_wc_shipment_tracking_hs_code",
)

ORIGIN_ALIASES = (
    "origin_country",
    "origin",
    "country_region_of_origin",
    "country_of_origin",
    "coo",
    "made_in",
    "meta_country_of_origin",
    "meta_origin_country",
)

JP_EXCLUDED_HS_PREFIXES = ("61", "4202", "6403", "6404")


def normalize_header(raw: str) -> str:
    cleaned = raw.lstrip("\ufeff").strip().lower()
    cleaned = re.sub(r"[^a-z0-9]+", "_", cleaned)
    return cleaned.strip("_")


def detect_platform(normalized_headers: Sequence[str]) -> str:
    header_set = set(normalized_headers)
    if (
        "variant_sku" in header_set
        or "variant_price" in header_set
        or "hs_harmonized_system_code" in header_set
        or (
            "handle" in header_set
            and (
                "cost_per_item" in header_set
                or "product_category" in header_set
                or "country_region_of_origin" in header_set
            )
        )
    ):
        return "shopify"

    if "regular_price" in header_set or (
        "categories" in header_set and ("name" in header_set or "sale_price" in header_set)
    ):
        return "woocommerce"

    if {"currency_code", "price", "title"}.issubset(header_set):
        return "etsy"

    return "dutymeter"


def find_column(
    header_map: Dict[str, Tuple[int, str]], aliases: Sequence[str]
) -> Optional[Tuple[int, str]]:
    for alias in aliases:
        if alias in header_map:
            return header_map[alias]
    return None


def parse_number(raw: str) -> Optional[float]:
    text = raw.strip()
    if not text:
        return None
    cleaned = re.sub(
        r"\b(USD|EUR|JPY|GBP|CAD|AUD|CNY|RMB|CHF|SEK|PLN|DKK|CZK|HUF|RON|BGN)\b",
        "",
        text,
        flags=re.IGNORECASE,
    )
    cleaned = re.sub(r"(CA|AU|US|CN|HK|NZ|SG)?[$€£¥₹₩₺%]", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\s+", "", cleaned)
    if "," in cleaned and "." in cleaned:
        if cleaned.rfind(",") > cleaned.rfind("."):
            cleaned = cleaned.replace(".", "").replace(",", ".")
        else:
            cleaned = cleaned.replace(",", "")
    elif "," in cleaned:
        if re.match(r"^[+-]?\d+,\d{1,2}$", cleaned):
            cleaned = cleaned.replace(",", ".")
        else:
            cleaned = cleaned.replace(",", "")
    try:
        return float(cleaned)
    except ValueError:
        return None


def is_shopify_gallery_row(
    row: Sequence[str],
    header_map: Dict[str, Tuple[int, str]],
    sku_col: Optional[Tuple[int, str]],
    price_col: Optional[Tuple[int, str]],
) -> bool:
    if "handle" not in header_map:
        return False
    has_image_col = any(
        key in header_map for key in ("image_src", "image_position", "variant_image")
    )
    if not has_image_col:
        return False

    def cell(col: Optional[Tuple[int, str]]) -> str:
        if col is None or col[0] >= len(row):
            return ""
        return row[col[0]].strip()

    handle_val = cell(header_map.get("handle"))
    sku_val = cell(sku_col) if sku_col and sku_col[1].lower() != "handle" else ""
    price_val = cell(price_col)
    img_val = ""
    for key in ("image_src", "image_position", "variant_image"):
        if key in header_map:
            img_val = cell(header_map[key])
            if img_val:
                break
    return bool(handle_val and not sku_val and not price_val and img_val)


def audit_csv(csv_path: Path) -> Dict[str, object]:
    with csv_path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.reader(handle)
        rows = [row for row in reader if any(cell.strip() for cell in row)]

    if not rows:
        raise ValueError("CSV file is empty.")

    raw_headers = rows[0]
    normalized_headers = [normalize_header(h) for h in raw_headers]
    header_map: Dict[str, Tuple[int, str]] = {}
    for idx, (norm, raw) in enumerate(zip(normalized_headers, raw_headers)):
        if norm and norm not in header_map:
            header_map[norm] = (idx, raw)

    platform = detect_platform(normalized_headers)
    sku_col = find_column(header_map, SKU_ALIASES)
    price_col = find_column(header_map, PRICE_ALIASES)
    cogs_col = find_column(header_map, COGS_ALIASES)
    hs_col = find_column(header_map, HS_ALIASES)
    origin_col = find_column(header_map, ORIGIN_ALIASES)
    handle_col = header_map.get("handle")

    total_product_rows = 0
    skipped_gallery_rows = 0
    missing_price_rows: List[str] = []
    missing_cogs_rows: List[str] = []
    missing_hs_rows: List[str] = []
    short_hs_rows: List[str] = []
    missing_origin_rows: List[str] = []
    jp_excluded_rows: List[str] = []

    handle_carry: Dict[str, Dict[str, str]] = {}

    for row_num, row in enumerate(rows[1:], start=2):
        if is_shopify_gallery_row(row, header_map, sku_col, price_col):
            skipped_gallery_rows += 1
            continue

        total_product_rows += 1

        def get_val(col: Optional[Tuple[int, str]]) -> str:
            if col is None or col[0] >= len(row):
                return ""
            return row[col[0]].strip()

        handle_val = get_val(handle_col)
        sku_val = get_val(sku_col) or handle_val or f"ROW-{row_num}"
        price_raw = get_val(price_col)
        cogs_raw = get_val(cogs_col)
        hs_raw = get_val(hs_col).lstrip("'").strip()
        origin_raw = get_val(origin_col)

        if handle_val:
            prior = handle_carry.get(handle_val, {})
            if not hs_raw and prior.get("hs"):
                hs_raw = prior["hs"]
            if not origin_raw and prior.get("origin"):
                origin_raw = prior["origin"]
            handle_carry[handle_val] = {
                "hs": hs_raw or prior.get("hs", ""),
                "origin": origin_raw or prior.get("origin", ""),
            }

        price_num = parse_number(price_raw)
        if price_num is None or price_num <= 0:
            missing_price_rows.append(f"line {row_num} ({sku_val})")

        cogs_num = parse_number(cogs_raw)
        if cogs_num is None or cogs_num < 0:
            missing_cogs_rows.append(f"line {row_num} ({sku_val})")

        if not hs_raw:
            missing_hs_rows.append(f"line {row_num} ({sku_val})")
        else:
            hs_digits = re.sub(r"[^0-9]", "", hs_raw)
            if len(hs_digits) < 4:
                short_hs_rows.append(f"line {row_num} ({sku_val}: '{hs_raw}')")
            elif hs_digits.startswith(JP_EXCLUDED_HS_PREFIXES):
                jp_excluded_rows.append(f"{sku_val} (HS {hs_digits[:6]})")

        if not origin_raw:
            missing_origin_rows.append(f"line {row_num} ({sku_val})")

    recommendations: List[str] = []
    if cogs_col is None:
        recommendations.append(
            "Add a 'Cost per item' or 'unit_cogs' column (WooCommerce core exports omit COGS unless a Cost of Goods plugin is active) to compute true DDP net margin."
        )
    if hs_col is None:
        recommendations.append(
            "Add an 'hs_code' (or Shopify 'HS (Harmonized System) code') column with 6-digit HS codes so 2026 US MFN, EU €3/HS subheading, and Japan exclusions map deterministically."
        )
    if origin_col is None:
        recommendations.append(
            "Add an 'origin_country' (ISO-2, e.g. CN, VN, IT, JP, US) column; otherwise DutyMeter defaults to CN."
        )
    if short_hs_rows:
        recommendations.append(
            "Some HS codes have fewer than 4 digits (check for spreadsheet leading-zero stripping; prefix HS cells with an apostrophe or format as Text)."
        )

    readiness_score = 100
    if total_product_rows > 0:
        readiness_score -= int(round(35 * (len(missing_price_rows) / total_product_rows)))
        readiness_score -= int(round(25 * (len(missing_hs_rows) / total_product_rows)))
        readiness_score -= int(round(25 * (len(missing_cogs_rows) / total_product_rows)))
        readiness_score -= int(round(15 * (len(missing_origin_rows) / total_product_rows)))
    readiness_score = max(0, min(100, readiness_score))

    return {
        "file": str(csv_path),
        "detected_platform": platform,
        "total_product_rows": total_product_rows,
        "skipped_shopify_gallery_rows": skipped_gallery_rows,
        "readiness_score_pct": readiness_score,
        "detected_columns": {
            "sku": sku_col[1] if sku_col else None,
            "price": price_col[1] if price_col else None,
            "cogs": cogs_col[1] if cogs_col else None,
            "hs_code": hs_col[1] if hs_col else None,
            "origin_country": origin_col[1] if origin_col else None,
        },
        "issues": {
            "missing_or_invalid_price_count": len(missing_price_rows),
            "missing_cogs_count": len(missing_cogs_rows),
            "missing_hs_code_count": len(missing_hs_rows),
            "short_hs_code_count": len(short_hs_rows),
            "missing_origin_count": len(missing_origin_rows),
            "sample_missing_price": missing_price_rows[:5],
            "sample_missing_cogs": missing_cogs_rows[:5],
            "sample_missing_hs": missing_hs_rows[:5],
            "sample_short_hs": short_hs_rows[:5],
            "sample_missing_origin": missing_origin_rows[:5],
        },
        "jp_10000_jpy_excluded_skus_count": len(jp_excluded_rows),
        "jp_10000_jpy_excluded_samples": jp_excluded_rows[:5],
        "recommendations": recommendations,
        "next_step": "Drop this CSV into https://dutymeter.com/bulk-csv/ for instant 100% browser-RAM 10,000-SKU 2026-2027 landed cost & DDP margin simulation (zero server upload).",
    }


def print_human_report(report: Dict[str, object]) -> None:
    cols = report["detected_columns"]  # type: ignore[assignment]
    issues = report["issues"]  # type: ignore[assignment]
    print("=== DutyMeter Local CSV Pre-Audit (Zero Upload) ===")
    print(f"File:              {report['file']}")
    print(f"Detected Platform: {report['detected_platform']}")
    print(
        f"Product Rows:      {report['total_product_rows']}"
        f" (skipped gallery rows: {report['skipped_shopify_gallery_rows']})"
    )
    print(f"Readiness Score:   {report['readiness_score_pct']}%")
    print("")
    print("Detected Columns:")
    for field in ("sku", "price", "cogs", "hs_code", "origin_country"):
        val = cols[field]  # type: ignore[index]
        status = f"OK ({val})" if val else "MISSING"
        print(f"  - {field:15s}: {status}")
    print("")
    print("Row Completeness Checks:")
    print(f"  - Missing/invalid price : {issues['missing_or_invalid_price_count']}")  # type: ignore[index]
    print(f"  - Missing COGS          : {issues['missing_cogs_count']}")  # type: ignore[index]
    print(f"  - Missing HS code       : {issues['missing_hs_code_count']}")  # type: ignore[index]
    print(f"  - Short HS (<4 digits)  : {issues['short_hs_code_count']}")  # type: ignore[index]
    print(f"  - Missing origin ISO-2  : {issues['missing_origin_count']}")  # type: ignore[index]
    print(
        f"  - Japan 10k JPY excluded: {report['jp_10000_jpy_excluded_skus_count']}"
        " (HS 61 knitwear / 4202 leather bags / 6403-6404 footwear)"
    )

    recs = report["recommendations"]  # type: ignore[assignment]
    if recs:
        print("")
        print("Recommendations:")
        for rec in recs:  # type: ignore[union-attr]
            print(f"  * {rec}")

    print("")
    print(f"Next Step -> {report['next_step']}")


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Inspect WooCommerce or Shopify product CSV headers locally and flag missing "
            "HS code / COGS / origin columns before bulk 2026 landed-cost simulation."
        )
    )
    parser.add_argument("csv_file", type=Path, help="Path to WooCommerce or Shopify CSV export")
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit machine-readable JSON audit report to stdout",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Exit with status 2 if price, HS code, or COGS values are missing",
    )
    args = parser.parse_args(argv)

    if not args.csv_file.is_file():
        print(f"Error: CSV file not found: {args.csv_file}", file=sys.stderr)
        return 1

    try:
        report = audit_csv(args.csv_file)
    except Exception as exc:  # noqa: BLE001
        print(f"Error auditing CSV: {exc}", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print_human_report(report)

    if args.strict:
        issues = report["issues"]  # type: ignore[assignment]
        has_gaps = (
            issues["missing_or_invalid_price_count"] > 0  # type: ignore[index]
            or issues["missing_cogs_count"] > 0  # type: ignore[index]
            or issues["missing_hs_code_count"] > 0  # type: ignore[index]
        )
        if has_gaps:
            return 2

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
