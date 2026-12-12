#!/usr/bin/env python3
"""
Zero-dependency Python 3 China+1 Supplier Origin Tariff Comparator CLI.

Compares 6 major manufacturing origins (CN, VN, IN, MX, KR, BD) shipping into
the Big-6 cross-border e-commerce destinations (US, EU/DE, UK/GB, CA, AU, JP)
by reading the authoritative JSON datasets directly from this repository:
  - data/hs-chapters-indicative-2026.json
  - data/us-2026-section321-mpf-rules.json
  - data/eu-2026-ioss-uhf-rules.json
  - data/jp-2026-60-percent-rule.json
  - data/uk-ca-au-thresholds-2026.json

Interactive browser-RAM tools (zero upload, up to 10,000 SKUs):
  - Supplier Origin Comparator: https://dutymeter.com/supplier-origin-tariff-comparison/
  - Bulk CSV Margin Simulator:  https://dutymeter.com/bulk-csv/

Usage:
    python3 snippets/origin-tariff-compare.py
    python3 snippets/origin-tariff-compare.py --dest US --category apparel_woven --price 45 --shipping 8 --annual-units 1000
    python3 snippets/origin-tariff-compare.py --dest EU --eu-country DE --category apparel_woven --price 220 --shipping 22 --currency EUR
    python3 snippets/origin-tariff-compare.py --dest CA --category sneakers_textile --price 85 --shipping 12 --currency USD --json
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple


REPO_ROOT = Path(__file__).resolve().parent.parent
HS_CHAPTERS_PATH = REPO_ROOT / "data" / "hs-chapters-indicative-2026.json"
US_RULES_PATH = REPO_ROOT / "data" / "us-2026-section321-mpf-rules.json"
EU_RULES_PATH = REPO_ROOT / "data" / "eu-2026-ioss-uhf-rules.json"
JP_RULES_PATH = REPO_ROOT / "data" / "jp-2026-60-percent-rule.json"
UK_CA_AU_PATH = REPO_ROOT / "data" / "uk-ca-au-thresholds-2026.json"

SUPPLIER_ORIGINS: Tuple[Tuple[str, str], ...] = (
    ("CN", "China"),
    ("VN", "Vietnam"),
    ("IN", "India"),
    ("MX", "Mexico"),
    ("KR", "South Korea"),
    ("BD", "Bangladesh"),
)

DEST_ALIASES: Dict[str, str] = {
    "US": "US",
    "USA": "US",
    "EU": "EU",
    "UK": "GB",
    "GB": "GB",
    "CA": "CA",
    "CAN": "CA",
    "AU": "AU",
    "AUS": "AU",
    "JP": "JP",
    "JPN": "JP",
}

ZERO_DECIMAL_CURRENCIES = {"JPY"}


def load_json(path: Path) -> Dict[str, Any]:
    if not path.is_file():
        raise FileNotFoundError(f"Required dataset file not found: {path}")
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def round_money(amount: float, currency: str) -> float:
    if currency.upper() in ZERO_DECIMAL_CURRENCIES:
        return float(round(amount))
    return round(amount + 1e-12, 2)


def convert_currency(
    amount: float,
    from_currency: str,
    to_currency: str,
    fx_rates_per_eur: Dict[str, float],
) -> float:
    src = from_currency.upper()
    dst = to_currency.upper()
    if src == dst:
        return amount
    if src not in fx_rates_per_eur:
        raise ValueError(f"Unsupported currency: {src}")
    if dst not in fx_rates_per_eur:
        raise ValueError(f"Unsupported currency: {dst}")
    return amount * (float(fx_rates_per_eur[dst]) / float(fx_rates_per_eur[src]))


def format_money(amount: float, currency: str) -> str:
    cur = currency.upper()
    symbols = {
        "USD": "$",
        "EUR": "€",
        "GBP": "£",
        "CAD": "CA$",
        "AUD": "A$",
        "JPY": "¥",
    }
    prefix = symbols.get(cur, f"{cur} ")
    sign = "-" if amount < 0 else ""
    abs_val = abs(amount)
    if cur in ZERO_DECIMAL_CURRENCIES:
        return f"{sign}{prefix}{int(round(abs_val)):,}"
    return f"{sign}{prefix}{abs_val:,.2f}"


def get_fta_preference(
    origin: str,
    dest_market: str,
    apply_fta: bool,
    uk_ca_au: Dict[str, Any],
) -> Tuple[Optional[float], Optional[str]]:
    if not apply_fta:
        return None, None

    if dest_market == "US":
        if origin == "MX":
            return 0.0, "USMCA 0% (CoO)"
        if origin == "KR":
            return 0.0, "KORUS 0% (CoO)"
        return None, None

    if dest_market == "EU":
        eu_ftas = {
            "VN": "EVFTA 0% (CoO)",
            "KR": "EU-KR FTA 0%",
            "MX": "EU-MX 0% (CoO)",
            "BD": "EU EBA 0% (LDC)",
        }
        if origin in eu_ftas:
            return 0.0, eu_ftas[origin]
        return None, None

    if dest_market == "GB":
        for item in uk_ca_au["markets"]["GB"]["preferential_ftas_over_135"]:
            if item["origin"] == origin:
                return float(item["indicative_duty_rate"]), f"{item['agreement']} 0%"
        return None, None

    if dest_market == "CA":
        for item in uk_ca_au["markets"]["CA"]["preferential_ftas"]:
            if item["origin"] == origin:
                return float(item["indicative_duty_rate"]), f"{item['agreement']} 0%"
        return None, None

    if dest_market == "AU":
        for item in uk_ca_au["markets"]["AU"]["preferential_ftas_over_1000"]:
            if item["origin"] == origin:
                return float(item["indicative_duty_rate"]), f"{item['agreement']} 0%"
        return None, None

    if dest_market == "JP":
        jp_ftas = {
            "VN": "VJEPA/CPTPP 0%",
            "MX": "JP-MX EPA 0%",
            "IN": "IJCEPA 0% (CoO)",
            "BD": "JP GSP LDC 0%",
        }
        if origin in jp_ftas:
            return 0.0, jp_ftas[origin]
        return None, None

    return None, None


def evaluate_origin_for_destination(
    *,
    origin_code: str,
    origin_name: str,
    dest_market: str,
    eu_member_state: str,
    chapter: Dict[str, Any],
    goods_dest: float,
    shipping_dest: float,
    dest_currency: str,
    cn_sec301_pct: float,
    apply_fta: bool,
    annual_units: int,
    us_rules: Dict[str, Any],
    eu_rules: Dict[str, Any],
    jp_rules: Dict[str, Any],
    uk_ca_au: Dict[str, Any],
) -> Dict[str, Any]:
    cif_dest = round_money(goods_dest + shipping_dest, dest_currency)
    base_mfn = float(chapter["mfn_rates"][dest_market])
    fta_rate, fta_label = get_fta_preference(origin_code, dest_market, apply_fta, uk_ca_au)
    effective_base_rate = fta_rate if fta_rate is not None else base_mfn

    duty_dest = 0.0
    customs_fees_dest = 0.0
    vat_gst_dest = 0.0
    regime = f"{dest_market} Base MFN"

    if dest_market == "US":
        surtax_rate = (max(0.0, cn_sec301_pct) / 100.0) if origin_code == "CN" else 0.0
        duty_dest = round_money(goods_dest * (effective_base_rate + surtax_rate), "USD")
        mpf = us_rules["merchandise_processing_fee_mpf"]
        formal_threshold = float(mpf["formal_entry_threshold_usd"])
        if goods_dest > formal_threshold:
            raw_mpf = goods_dest * float(mpf["formal_entry_ad_valorem_rate"])
            customs_fees_dest = round_money(
                min(float(mpf["formal_entry_max_usd"]), max(float(mpf["formal_entry_min_usd"]), raw_mpf)),
                "USD",
            )
        else:
            customs_fees_dest = round_money(float(mpf["informal_entry_automated_usd"]), "USD")
        vat_gst_dest = 0.0
        if origin_code == "CN" and surtax_rate > 0:
            regime = f"MFN + {cn_sec301_pct:g}% Sec 301"
        elif fta_label:
            regime = fta_label
        else:
            regime = "US MFN (No Sec 301)"

    elif dest_market == "EU":
        state_entry = next(
            (m for m in eu_rules["member_state_vat_rates_2026"] if m["code"] == eu_member_state),
            None,
        )
        if state_entry is None:
            raise ValueError(f"Unknown EU member state code: {eu_member_state}")
        tax_treatment = chapter.get("tax_treatment", "STANDARD")
        if tax_treatment == "REDUCED_FOOD":
            vat_rate = float(state_entry["reduced_food_vat"])
        elif tax_treatment == "REDUCED_BOOK":
            vat_rate = float(state_entry["reduced_book_vat"])
        else:
            vat_rate = float(state_entry["standard_vat"])

        threshold_eur = float(eu_rules["low_value_intrinsic_threshold_eur"])
        if goods_dest <= threshold_eur:
            flat_ms = next(m for m in eu_rules["milestones"] if m["code"] == "EU_2026_FLAT_DUTY_3EUR")
            uhf_ms = next(m for m in eu_rules["milestones"] if m["code"] == "EU_2026_UHF")
            duty_dest = round_money(float(flat_ms["flat_duty_per_distinct_hs_subheading_eur"]), "EUR")
            customs_fees_dest = round_money(float(uhf_ms["direct_non_eu_parcel_uhf_eur"]), "EUR")
            regime = "EU €3 Flat + €2 UHF (<=€150)"
        else:
            duty_dest = round_money(cif_dest * effective_base_rate, "EUR")
            customs_fees_dest = 0.0
            regime = fta_label or "EU TARIC MFN (>€150)"
        vat_base = round_money(cif_dest + duty_dest + customs_fees_dest, "EUR")
        vat_gst_dest = round_money(vat_base * vat_rate, "EUR")

    elif dest_market == "GB":
        gb_rules = uk_ca_au["markets"]["GB"]
        threshold_gbp = float(gb_rules["duty_de_minimis_threshold_gbp"])
        tax_treatment = chapter.get("tax_treatment", "STANDARD")
        if tax_treatment == "REDUCED_FOOD":
            vat_rate = float(gb_rules["vat_rates"]["reduced_food"])
        elif tax_treatment == "REDUCED_BOOK":
            vat_rate = float(gb_rules["vat_rates"]["reduced_book"])
        else:
            vat_rate = float(gb_rules["vat_rates"]["standard"])

        if goods_dest <= threshold_gbp:
            duty_dest = 0.0
            regime = "UK <=£135 · £0 Duty"
        else:
            duty_dest = round_money(cif_dest * effective_base_rate, "GBP")
            regime = fta_label or "UKGT MFN (>£135)"
        vat_base = round_money(cif_dest + duty_dest, "GBP")
        vat_gst_dest = round_money(vat_base * vat_rate, "GBP")

    elif dest_market == "CA":
        ca_rules = uk_ca_au["markets"]["CA"]
        usmca_cfg = ca_rules["usmca_cusma_courier_thresholds_cad"]
        is_usmca_origin = origin_code in usmca_cfg["eligible_origins"]
        duty_threshold = float(usmca_cfg["duty_exempt_threshold_cad"]) if is_usmca_origin else float(ca_rules["general_ciro_threshold_cad"])
        tax_threshold = float(usmca_cfg["tax_exempt_threshold_cad"]) if is_usmca_origin else float(ca_rules["general_ciro_threshold_cad"])

        tax_treatment = chapter.get("tax_treatment", "STANDARD")
        if tax_treatment == "REDUCED_FOOD":
            gst_rate = float(ca_rules["tax_rates"]["reduced_food_gst"])
        elif tax_treatment == "REDUCED_BOOK":
            gst_rate = float(ca_rules["tax_rates"]["reduced_book_gst"])
        else:
            gst_rate = float(ca_rules["tax_rates"]["federal_gst"])

        if goods_dest <= duty_threshold:
            duty_dest = 0.0
            regime = "CUSMA <=CA$150 Duty-Free" if is_usmca_origin else "CIRO <=CA$20 Exempt"
        else:
            duty_dest = round_money(goods_dest * effective_base_rate, "CAD")
            regime = fta_label or "CBSA MFN (>CA$20)"

        if goods_dest <= tax_threshold:
            vat_gst_dest = 0.0
        else:
            vat_gst_dest = round_money((goods_dest + duty_dest) * gst_rate, "CAD")

    elif dest_market == "AU":
        au_rules = uk_ca_au["markets"]["AU"]
        threshold_aud = float(au_rules["duty_de_minimis_threshold_aud"])
        gst_rate = float(au_rules["lvig_gst_rules"]["gst_rate"])
        if goods_dest <= threshold_aud:
            duty_dest = 0.0
            regime = "AU <=A$1k · $0 Duty"
        else:
            duty_dest = round_money(goods_dest * effective_base_rate, "AUD")
            regime = fta_label or "ABF MFN (>A$1k)"
        vat_gst_dest = round_money((cif_dest + duty_dest) * gst_rate, "AUD")

    elif dest_market == "JP":
        threshold_jpy = float(jp_rules["de_minimis_customs_value_threshold_jpy"])
        excluded = bool(chapter.get("jp_duty_free_excluded", False))
        tax_treatment = chapter.get("tax_treatment", "STANDARD")
        jct_rate = (
            float(jp_rules["jct_rates"]["reduced_food_and_supplements"])
            if tax_treatment == "REDUCED_FOOD"
            else float(jp_rules["jct_rates"]["standard"])
        )
        # B2C commercial comparison uses CIF valuation with 1,000 / 100 JPY truncation
        if cif_dest <= threshold_jpy and not excluded:
            duty_dest = 0.0
            vat_gst_dest = 0.0
            regime = "JP <=¥10k Exempt"
        else:
            base_1000 = math.floor(cif_dest / 1000.0) * 1000.0
            duty_dest = math.floor((base_1000 * effective_base_rate) / 100.0) * 100.0
            jct_base = math.floor((cif_dest + duty_dest) / 1000.0) * 1000.0
            vat_gst_dest = math.floor((jct_base * jct_rate) / 100.0) * 100.0
            regime = fta_label or ("JP Excluded MFN" if excluded and cif_dest <= threshold_jpy else "JP Base MFN")

    total_taxes_fees = round_money(duty_dest + customs_fees_dest + vat_gst_dest, dest_currency)
    unit_landed = round_money(cif_dest + total_taxes_fees, dest_currency)
    annual_landed = round_money(unit_landed * annual_units, dest_currency)

    return {
        "origin_code": origin_code,
        "origin_name": origin_name,
        "regime": regime,
        "unit_duty_dest": duty_dest,
        "unit_customs_fees_dest": customs_fees_dest,
        "unit_vat_gst_dest": vat_gst_dest,
        "unit_taxes_and_fees_dest": total_taxes_fees,
        "unit_landed_dest": unit_landed,
        "annual_landed_dest": annual_landed,
    }


def compare_supplier_origins(
    *,
    dest_arg: str,
    eu_country: str,
    category_id: str,
    item_price: float,
    shipping_cost: float,
    currency: str,
    annual_units: int,
    cn_sec301_pct: float,
    apply_fta: bool,
) -> Dict[str, Any]:
    hs_data = load_json(HS_CHAPTERS_PATH)
    us_rules = load_json(US_RULES_PATH)
    eu_rules = load_json(EU_RULES_PATH)
    jp_rules = load_json(JP_RULES_PATH)
    uk_ca_au = load_json(UK_CA_AU_PATH)

    eu_codes = {m["code"] for m in eu_rules["member_state_vat_rates_2026"]}
    raw_dest = dest_arg.strip().upper()
    if raw_dest in eu_codes:
        dest_market = "EU"
        eu_member_state = raw_dest
    elif raw_dest in DEST_ALIASES:
        dest_market = DEST_ALIASES[raw_dest]
        eu_member_state = eu_country.strip().upper()
    else:
        raise ValueError(
            f"Unsupported destination '{dest_arg}'. Use US, EU (or EU ISO-2 like DE/FR), UK/GB, CA, AU, or JP."
        )

    chapter = next((c for c in hs_data["chapters"] if c["id"] == category_id), None)
    if chapter is None:
        valid_ids = ", ".join(c["id"] for c in hs_data["chapters"])
        raise ValueError(f"Unknown category '{category_id}'. Valid IDs: {valid_ids}")

    dest_currency_map = {
        "US": "USD",
        "EU": "EUR",
        "GB": "GBP",
        "CA": "CAD",
        "AU": "AUD",
        "JP": "JPY",
    }
    dest_currency = dest_currency_map[dest_market]
    fx_rates = uk_ca_au["ecb_fallback_fx_rates_per_eur"]["rates"]

    goods_dest = convert_currency(item_price, currency, dest_currency, fx_rates)
    shipping_dest = convert_currency(shipping_cost, currency, dest_currency, fx_rates)

    rows = [
        evaluate_origin_for_destination(
            origin_code=code,
            origin_name=name,
            dest_market=dest_market,
            eu_member_state=eu_member_state,
            chapter=chapter,
            goods_dest=goods_dest,
            shipping_dest=shipping_dest,
            dest_currency=dest_currency,
            cn_sec301_pct=cn_sec301_pct,
            apply_fta=apply_fta,
            annual_units=annual_units,
            us_rules=us_rules,
            eu_rules=eu_rules,
            jp_rules=jp_rules,
            uk_ca_au=uk_ca_au,
        )
        for code, name in SUPPLIER_ORIGINS
    ]

    cn_row = next(r for r in rows if r["origin_code"] == "CN")
    cn_landed = cn_row["unit_landed_dest"]

    rows.sort(key=lambda r: (r["unit_landed_dest"], r["unit_duty_dest"], r["origin_code"]))
    for idx, row in enumerate(rows, start=1):
        unit_savings = round_money(cn_landed - row["unit_landed_dest"], dest_currency)
        batch_savings = round_money(unit_savings * annual_units, dest_currency)
        row["rank"] = idx
        row["savings_vs_china_unit_dest"] = unit_savings
        row["savings_vs_china_batch_dest"] = batch_savings

    dest_label = f"EU ({eu_member_state})" if dest_market == "EU" else dest_market
    return {
        "destination": dest_label,
        "destination_market": dest_market,
        "destination_currency": dest_currency,
        "category_id": chapter["id"],
        "category_name": chapter["name"],
        "hs_prefix": chapter["hs_prefix"],
        "input_currency": currency.upper(),
        "item_price": item_price,
        "shipping_cost": shipping_cost,
        "annual_units": annual_units,
        "china_sec301_pct": cn_sec301_pct if dest_market == "US" else 0.0,
        "fta_preferences_enabled": apply_fta,
        "rows": rows,
        "best_origin": rows[0]["origin_code"],
        "max_unit_savings_vs_china_dest": rows[0]["savings_vs_china_unit_dest"],
        "max_batch_savings_vs_china_dest": rows[0]["savings_vs_china_batch_dest"],
        "interactive_comparator_url": "https://dutymeter.com/supplier-origin-tariff-comparison/",
        "bulk_csv_url": "https://dutymeter.com/bulk-csv/",
    }


def render_table(report: Dict[str, Any]) -> str:
    cur = report["destination_currency"]
    lines = [
        f"=== 2026 Supplier Origin Tariff Comparison -> {report['destination']} ({cur}) ===",
        f"Category: {report['category_name']} (HS {report['hs_prefix']})",
        f"Unit Goods + Freight: {format_money(report['item_price'], report['input_currency'])} + "
        f"{format_money(report['shipping_cost'], report['input_currency'])} | "
        f"Annual Volume: {report['annual_units']:,} units",
        f"Assumptions: FTA CoO={'Enabled' if report['fta_preferences_enabled'] else 'Disabled'}"
        + (f" | China US Sec 301={report['china_sec301_pct']:g}%" if report["destination_market"] == "US" else ""),
        "",
        f"{'Rank':<5} {'Origin':<16} {'Regime':<28} {'Duty':>10} {'Fees':>9} {'VAT/GST':>10} {'Landed':>11} {'Save/Unit':>11} {'Save/Yr':>13}",
        "-" * 121,
    ]
    for r in report["rows"]:
        origin_str = f"{r['origin_name']} ({r['origin_code']})"
        if r["origin_code"] == "CN":
            save_u = "Baseline"
            save_b = "Baseline"
        else:
            su = r["savings_vs_china_unit_dest"]
            sb = r["savings_vs_china_batch_dest"]
            save_u = ("+" if su > 0 else "") + format_money(su, cur)
            save_b = ("+" if sb > 0 else "") + format_money(sb, cur)
        lines.append(
            f"#{r['rank']:<4} {origin_str:<16} {r['regime']:<28} "
            f"{format_money(r['unit_duty_dest'], cur):>10} "
            f"{format_money(r['unit_customs_fees_dest'], cur):>9} "
            f"{format_money(r['unit_vat_gst_dest'], cur):>10} "
            f"{format_money(r['unit_landed_dest'], cur):>11} "
            f"{save_u:>11} {save_b:>13}"
        )
    lines.extend(
        [
            "",
            f"Lowest-cost origin: {report['best_origin']} "
            f"(saves up to {format_money(report['max_unit_savings_vs_china_dest'], cur)}/unit · "
            f"{format_money(report['max_batch_savings_vs_china_dest'], cur)}/yr vs CN).",
            f"Interactive browser comparator (zero upload): {report['interactive_comparator_url']}",
            f"10,000-SKU Shopify/WooCommerce CSV simulator: {report['bulk_csv_url']}",
        ]
    )
    return "\n".join(lines)


def parse_args(argv: Optional[Sequence[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Compare 2026 import duty & landed cost across CN, VN, IN, MX, KR, BD into US, EU, UK, CA, AU, JP."
    )
    parser.add_argument("--dest", default="US", help="Destination market: US, EU (or DE/FR/NL...), UK/GB, CA, AU, JP (default: US)")
    parser.add_argument("--eu-country", default="DE", help="EU member state ISO-2 code when --dest EU (default: DE)")
    parser.add_argument("--category", default="apparel_woven", help="HS category ID from data/hs-chapters-indicative-2026.json (default: apparel_woven)")
    parser.add_argument("--price", type=float, default=45.0, help="Unit goods value (default: 45.0)")
    parser.add_argument("--shipping", type=float, default=8.0, help="Unit freight cost (default: 8.0)")
    parser.add_argument("--currency", default="USD", help="Input currency: USD, EUR, GBP, CAD, AUD, JPY (default: USD)")
    parser.add_argument("--annual-units", type=int, default=1000, help="Annual sourcing volume for batch savings (default: 1000)")
    parser.add_argument("--cn-sec301", type=float, default=25.0, help="China US Section 301 / additional surtax %% (default: 25.0)")
    parser.add_argument("--no-fta", action="store_true", help="Disable indicative 0%% FTA Certificate of Origin preferences")
    parser.add_argument("--json", action="store_true", help="Output structured JSON instead of table")
    return parser.parse_args(argv)


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = parse_args(argv)
    try:
        report = compare_supplier_origins(
            dest_arg=args.dest,
            eu_country=args.eu_country,
            category_id=args.category,
            item_price=max(0.0, args.price),
            shipping_cost=max(0.0, args.shipping),
            currency=args.currency,
            annual_units=max(1, args.annual_units),
            cn_sec301_pct=max(0.0, args.cn_sec301),
            apply_fta=not args.no_fta,
        )
    except Exception as exc:  # noqa: BLE001
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(render_table(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
