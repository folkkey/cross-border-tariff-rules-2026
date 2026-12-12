#!/usr/bin/env python3
"""
Zero-dependency Python 3 quick-check for:
  1) EU 2026-2027 Interim EUR 3.00 flat duty per distinct HS subheading +
     Union Handling Fee (EUR 2.00 direct non-EU parcel vs EUR 0.50 EU 3PL warehouse)
     with EU VAT Directive Art. 85-86 cascading VAT on (CIF + Duty + UHF).
  2) US 2026-2027 Section 321 ($0 de minimis) & CBP Merchandise Processing Fee (MPF):
     Informal automated ($2.62, <= $2,500) vs Dutiable Postal ($7.20) vs
     Formal Entry (0.3464%, min $32.71 / max $634.62, > $2,500) cliff analysis.

Reads authoritative parameters directly from the repository JSON files:
  - data/eu-2026-ioss-uhf-rules.json
  - data/us-2026-section321-mpf-rules.json

Usage:
    python3 snippets/eu-multi-hs-mpf-quickcheck.py
    python3 snippets/eu-multi-hs-mpf-quickcheck.py --eu-value 95 --eu-shipping 12 --eu-hs-lines 3 --eu-country DE
    python3 snippets/eu-multi-hs-mpf-quickcheck.py --us-fob 2600 --us-category apparel_knit --json
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence


REPO_ROOT = Path(__file__).resolve().parent.parent
EU_RULES_PATH = REPO_ROOT / "data" / "eu-2026-ioss-uhf-rules.json"
US_RULES_PATH = REPO_ROOT / "data" / "us-2026-section321-mpf-rules.json"


def load_json(path: Path) -> Dict[str, Any]:
    if not path.is_file():
        raise FileNotFoundError(f"Required dataset file not found: {path}")
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def _find_milestone(milestones: List[Dict[str, Any]], code: str) -> Dict[str, Any]:
    for item in milestones:
        if item.get("code") == code:
            return item
    raise KeyError(f"Milestone '{code}' missing in dataset")


def compute_eu_multi_hs(
    eu_rules: Dict[str, Any],
    intrinsic_eur: float,
    shipping_eur: float,
    distinct_hs_lines: int,
    member_state: str,
    category_id: str,
) -> Dict[str, Any]:
    flat_milestone = _find_milestone(eu_rules["milestones"], "EU_2026_FLAT_DUTY_3EUR")
    uhf_milestone = _find_milestone(eu_rules["milestones"], "EU_2026_UHF")

    threshold_eur = float(eu_rules["low_value_intrinsic_threshold_eur"])
    flat_duty_per_hs = float(flat_milestone["flat_duty_per_distinct_hs_subheading_eur"])
    direct_uhf = float(uhf_milestone["direct_non_eu_parcel_uhf_eur"])
    eu_3pl_uhf = float(uhf_milestone["eu_warehouse_dispatched_uhf_eur"])

    state_code = member_state.strip().upper()
    vat_entry = next(
        (m for m in eu_rules["member_state_vat_rates_2026"] if m["code"] == state_code),
        None,
    )
    if vat_entry is None:
        raise ValueError(f"Unknown EU member state ISO-2 code: '{member_state}'")

    vat_rate = float(vat_entry["standard_vat"])
    if category_id == "supplements_food":
        vat_rate = float(vat_entry["reduced_food_vat"])
    elif category_id == "books_printed":
        vat_rate = float(vat_entry["reduced_book_vat"])

    mfn_entry = next(
        (c for c in eu_rules["indicative_mfn_rates_over_150_eur"] if c["category_id"] == category_id),
        None,
    )
    mfn_rate = float(mfn_entry["eu_mfn_rate"]) if mfn_entry else 0.0

    cif_eur = round(intrinsic_eur + shipping_eur, 2)
    is_low_value = intrinsic_eur <= threshold_eur

    if is_low_value:
        duty_regime = "EU_2026_INTERIM_FLAT_3EUR_PER_HS"
        customs_duty_eur = round(flat_duty_per_hs * distinct_hs_lines, 2)
        direct_uhf_applied = direct_uhf
        eu_3pl_uhf_applied = eu_3pl_uhf
    else:
        duty_regime = "EU_AD_VALOREM_OVER_150_EUR"
        customs_duty_eur = round(cif_eur * mfn_rate, 2)
        direct_uhf_applied = 0.0
        eu_3pl_uhf_applied = 0.0

    direct_vat_base = round(cif_eur + customs_duty_eur + direct_uhf_applied, 2)
    direct_vat_eur = round(direct_vat_base * vat_rate, 2)
    direct_total_taxes_eur = round(customs_duty_eur + direct_uhf_applied + direct_vat_eur, 2)
    direct_landed_eur = round(cif_eur + direct_total_taxes_eur, 2)

    eu_3pl_vat_base = round(cif_eur + customs_duty_eur + eu_3pl_uhf_applied, 2)
    eu_3pl_vat_eur = round(eu_3pl_vat_base * vat_rate, 2)
    eu_3pl_total_taxes_eur = round(customs_duty_eur + eu_3pl_uhf_applied + eu_3pl_vat_eur, 2)
    eu_3pl_landed_eur = round(cif_eur + eu_3pl_total_taxes_eur, 2)

    uhf_and_vat_savings_eur = round(direct_landed_eur - eu_3pl_landed_eur, 2)

    return {
        "member_state": state_code,
        "member_state_name": vat_entry["name"],
        "category_id": category_id,
        "vat_rate": vat_rate,
        "intrinsic_value_eur": round(intrinsic_eur, 2),
        "shipping_eur": round(shipping_eur, 2),
        "cif_eur": cif_eur,
        "distinct_hs_lines": distinct_hs_lines,
        "duty_regime": duty_regime,
        "customs_duty_eur": customs_duty_eur,
        "direct_non_eu": {
            "uhf_eur": direct_uhf_applied,
            "vat_taxable_base_eur": direct_vat_base,
            "import_vat_eur": direct_vat_eur,
            "total_customs_and_vat_eur": direct_total_taxes_eur,
            "total_landed_cost_eur": direct_landed_eur,
            "effective_tax_burden_pct": round((direct_total_taxes_eur / intrinsic_eur) * 100, 2)
            if intrinsic_eur > 0
            else 0.0,
        },
        "eu_3pl_warehouse": {
            "uhf_eur": eu_3pl_uhf_applied,
            "vat_taxable_base_eur": eu_3pl_vat_base,
            "import_vat_eur": eu_3pl_vat_eur,
            "total_customs_and_vat_eur": eu_3pl_total_taxes_eur,
            "total_landed_cost_eur": eu_3pl_landed_eur,
            "effective_tax_burden_pct": round((eu_3pl_total_taxes_eur / intrinsic_eur) * 100, 2)
            if intrinsic_eur > 0
            else 0.0,
        },
        "eu_3pl_savings_per_parcel_eur": uhf_and_vat_savings_eur,
    }


def compute_us_mpf(
    us_rules: Dict[str, Any],
    fob_usd: float,
    category_id: str,
    channel: str,
    extra_tariff_rate: float = 0.0,
) -> Dict[str, Any]:
    mpf_cfg = us_rules["merchandise_processing_fee_mpf"]
    formal_threshold = float(mpf_cfg["formal_entry_threshold_usd"])
    informal_auto_mpf = float(mpf_cfg["informal_entry_automated_usd"])
    postal_fee = float(mpf_cfg["dutiable_postal_processing_fee_usd"])
    formal_rate = float(mpf_cfg["formal_entry_ad_valorem_rate"])
    formal_min = float(mpf_cfg["formal_entry_min_usd"])
    formal_max = float(mpf_cfg["formal_entry_max_usd"])

    cat_entry = next(
        (c for c in us_rules["indicative_base_mfn_rates"] if c["category_id"] == category_id),
        None,
    )
    if cat_entry is None:
        raise ValueError(f"Unknown US category_id: '{category_id}'")

    mfn_rate = float(cat_entry["us_mfn_rate"])
    base_duty_usd = round(fob_usd * mfn_rate, 2)
    extra_duty_usd = round(fob_usd * extra_tariff_rate, 2)

    normalized_channel = channel.strip().lower()
    if fob_usd > formal_threshold:
        entry_type = "FORMAL_ENTRY"
        raw_formal_mpf = fob_usd * formal_rate
        mpf_usd = round(min(max(raw_formal_mpf, formal_min), formal_max), 2)
    elif normalized_channel == "postal":
        entry_type = "INFORMAL_POSTAL"
        mpf_usd = round(postal_fee, 2)
    else:
        entry_type = "INFORMAL_AUTOMATED"
        mpf_usd = round(informal_auto_mpf, 2)

    total_cbp_charges_usd = round(base_duty_usd + extra_duty_usd + mpf_usd, 2)

    # Compare informal automated vs formal minimum cliff at $2,500
    cliff_jump_usd = round(formal_min - informal_auto_mpf, 2)

    return {
        "fob_value_usd": round(fob_usd, 2),
        "category_id": category_id,
        "hs_prefix": cat_entry["hs_prefix"],
        "channel": normalized_channel,
        "de_minimis_usd": float(us_rules["active_de_minimis_threshold_usd"]),
        "formal_entry_threshold_usd": formal_threshold,
        "entry_type": entry_type,
        "us_base_mfn_rate": mfn_rate,
        "extra_tariff_rate": extra_tariff_rate,
        "base_mfn_duty_usd": base_duty_usd,
        "extra_tariff_duty_usd": extra_duty_usd,
        "mpf_usd": mpf_usd,
        "total_cbp_duty_and_mpf_usd": total_cbp_charges_usd,
        "effective_cbp_pct_of_fob": round((total_cbp_charges_usd / fob_usd) * 100, 2)
        if fob_usd > 0
        else 0.0,
        "formal_cliff_delta_usd": cliff_jump_usd,
    }


def print_human_summary(
    eu_result: Dict[str, Any],
    eu_matrix: List[Dict[str, Any]],
    us_result: Dict[str, Any],
    us_cliff_compare: List[Dict[str, Any]],
) -> None:
    print("=== 2026-2027 EU Multi-HS Flat Duty + UHF & US CBP MPF Quick-Check ===")
    print("")
    print(
        f"[1] EU Multi-HS Parcel ({eu_result['member_state']} / {eu_result['member_state_name']}, "
        f"VAT {eu_result['vat_rate']*100:.1f}%, Intrinsic EUR {eu_result['intrinsic_value_eur']:.2f}, "
        f"Shipping EUR {eu_result['shipping_eur']:.2f}, {eu_result['distinct_hs_lines']} distinct HS line(s))"
    )
    print(f"    Regime:              {eu_result['duty_regime']}")
    print(f"    Customs Duty:        EUR {eu_result['customs_duty_eur']:.2f}")
    d = eu_result["direct_non_eu"]
    w = eu_result["eu_3pl_warehouse"]
    print(
        f"    Direct non-EU:       UHF EUR {d['uhf_eur']:.2f} | Import VAT EUR {d['import_vat_eur']:.2f} "
        f"| Total Taxes EUR {d['total_customs_and_vat_eur']:.2f} ({d['effective_tax_burden_pct']:.2f}% of goods)"
    )
    print(
        f"    EU 3PL Warehouse:    UHF EUR {w['uhf_eur']:.2f} | Import VAT EUR {w['import_vat_eur']:.2f} "
        f"| Total Taxes EUR {w['total_customs_and_vat_eur']:.2f} ({w['effective_tax_burden_pct']:.2f}% of goods)"
    )
    print(
        f"    EU 3PL Savings:      EUR {eu_result['eu_3pl_savings_per_parcel_eur']:.2f}/parcel "
        "(UHF delta EUR 1.50 + cascading VAT saved)"
    )
    print("")
    print("    Multi-HS Basket Sensitivity (same parcel value, varying distinct HS lines):")
    print("    HS Lines | Flat Duty | Direct UHF+VAT | EU 3PL UHF+VAT | Direct Burden")
    for row in eu_matrix:
        rd = row["direct_non_eu"]
        rw = row["eu_3pl_warehouse"]
        print(
            f"    {row['distinct_hs_lines']:>8d} | EUR {row['customs_duty_eur']:>5.2f} | "
            f"EUR {rd['uhf_eur'] + rd['import_vat_eur']:>10.2f} | "
            f"EUR {rw['uhf_eur'] + rw['import_vat_eur']:>10.2f} | "
            f"{rd['effective_tax_burden_pct']:>6.2f}%"
        )

    print("")
    print(
        f"[2] US CBP Section 321 ($0 De Minimis) & MPF ({us_result['category_id']}, "
        f"HS {us_result['hs_prefix']}, FOB USD {us_result['fob_value_usd']:.2f}, channel={us_result['channel']})"
    )
    print(f"    Entry Type:          {us_result['entry_type']}")
    print(
        f"    Base MFN Duty:       USD {us_result['base_mfn_duty_usd']:.2f} "
        f"({us_result['us_base_mfn_rate']*100:.1f}%)"
    )
    if us_result["extra_tariff_rate"] > 0:
        print(
            f"    Extra Tariff Duty:   USD {us_result['extra_tariff_duty_usd']:.2f} "
            f"({us_result['extra_tariff_rate']*100:.1f}%)"
        )
    print(f"    CBP MPF:             USD {us_result['mpf_usd']:.2f}")
    print(
        f"    Total CBP Charges:   USD {us_result['total_cbp_duty_and_mpf_usd']:.2f} "
        f"({us_result['effective_cbp_pct_of_fob']:.2f}% of FOB)"
    )
    print("")
    print("    US $2,500 Informal vs Formal Entry Cliff Comparison:")
    print("    FOB Value  | Channel | Entry Type         | MPF       | Total Duty+MPF")
    for row in us_cliff_compare:
        print(
            f"    ${row['fob_value_usd']:>9.2f} | {row['channel']:<7s} | "
            f"{row['entry_type']:<18s} | ${row['mpf_usd']:>8.2f} | "
            f"${row['total_cbp_duty_and_mpf_usd']:>10.2f}"
        )

    print("")
    print("Interactive calculators (100% browser-local):")
    print("  - EU EUR 3/HS Multi-HS Calculator: https://dutymeter.com/eu-3-euro-flat-duty-multi-hs-calculator/")
    print("  - US Informal vs Formal MPF:       https://dutymeter.com/us-mpf-informal-vs-formal-entry-calculator/")
    print("  - Bulk 10,000-SKU CSV Simulator:   https://dutymeter.com/bulk-csv/")


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Compute EU 2026 EUR 3/HS + EUR 2/0.50 UHF and US CBP Informal vs Formal MPF "
            "directly from this repository's open JSON datasets."
        )
    )
    parser.add_argument("--eu-value", type=float, default=95.0, help="EU intrinsic goods value in EUR (default: 95)")
    parser.add_argument("--eu-shipping", type=float, default=12.0, help="EU shipping cost in EUR (default: 12)")
    parser.add_argument("--eu-hs-lines", type=int, default=3, help="Distinct HS subheadings in EU parcel (default: 3)")
    parser.add_argument("--eu-country", type=str, default="DE", help="EU destination ISO-2 code (default: DE)")
    parser.add_argument("--eu-category", type=str, default="apparel_knit", help="EU HS category ID (default: apparel_knit)")
    parser.add_argument("--us-fob", type=float, default=120.0, help="US shipment FOB value in USD (default: 120)")
    parser.add_argument("--us-category", type=str, default="apparel_knit", help="US HS category ID (default: apparel_knit)")
    parser.add_argument("--us-channel", choices=("courier", "postal"), default="courier", help="US shipping channel (default: courier)")
    parser.add_argument("--us-extra-tariff", type=float, default=0.0, help="Optional extra US tariff decimal e.g. 0.25 for 25%% (default: 0.0)")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    args = parser.parse_args(argv)

    if args.eu_value <= 0 or args.eu_hs_lines < 1 or args.us_fob <= 0:
        print("Error: --eu-value, --eu-hs-lines, and --us-fob must be positive.", file=sys.stderr)
        return 1

    eu_rules = load_json(EU_RULES_PATH)
    us_rules = load_json(US_RULES_PATH)

    eu_result = compute_eu_multi_hs(
        eu_rules=eu_rules,
        intrinsic_eur=args.eu_value,
        shipping_eur=args.eu_shipping,
        distinct_hs_lines=args.eu_hs_lines,
        member_state=args.eu_country,
        category_id=args.eu_category,
    )
    eu_matrix = [
        compute_eu_multi_hs(
            eu_rules=eu_rules,
            intrinsic_eur=args.eu_value,
            shipping_eur=args.eu_shipping,
            distinct_hs_lines=n,
            member_state=args.eu_country,
            category_id=args.eu_category,
        )
        for n in (1, 2, 3, 5)
    ]

    us_result = compute_us_mpf(
        us_rules=us_rules,
        fob_usd=args.us_fob,
        category_id=args.us_category,
        channel=args.us_channel,
        extra_tariff_rate=args.us_extra_tariff,
    )
    us_cliff_compare = [
        compute_us_mpf(us_rules, 120.0, args.us_category, "courier", args.us_extra_tariff),
        compute_us_mpf(us_rules, 120.0, args.us_category, "postal", args.us_extra_tariff),
        compute_us_mpf(us_rules, 2499.0, args.us_category, "courier", args.us_extra_tariff),
        compute_us_mpf(us_rules, 2501.0, args.us_category, "courier", args.us_extra_tariff),
        compute_us_mpf(us_rules, 15000.0, args.us_category, "courier", args.us_extra_tariff),
    ]

    if args.json:
        print(
            json.dumps(
                {
                    "schema_version": "2026.12.2",
                    "eu_multi_hs": eu_result,
                    "eu_hs_line_matrix": eu_matrix,
                    "us_mpf": us_result,
                    "us_cliff_comparison": us_cliff_compare,
                },
                indent=2,
            )
        )
    else:
        print_human_summary(eu_result, eu_matrix, us_result, us_cliff_compare)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
