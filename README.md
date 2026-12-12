# Cross-Border Tariff Rules 2026–2027 (Open JSON Dataset, CSV Templates & Python CLI Helpers)

> **Live Open-Data Reference & Interactive Preview:** [https://folkkey.github.io/cross-border-tariff-rules-2026/](https://folkkey.github.io/cross-border-tariff-rules-2026/)

Machine-readable JSON rulesets, native **Shopify / WooCommerce / Etsy** product catalog CSV templates, zero-dependency **Python 3** calculators & pre-audit helpers, and a drop-in **Shopify Custom Liquid** duty widget snippet modeling the **2026–2027 global de minimis & low-value parcel tariff overhaul** across the **United States**, **European Union (27 Member States)**, and **Japan**.

Maintained as open data (MIT) from the deterministic rules powering **[DutyMeter](https://dutymeter.com/)** — a 100% browser-local landed cost, import duty, and DDP margin calculator where supplier COGS never leave your device.

---

## 2026–2027 Tariff & De Minimis Quick Comparison

| Jurisdiction | Legacy Rule | 2026–2027 Active Rule | Valuation & Key Fees | Interactive Tool |
| --- | --- | --- | --- | --- |
| **United States (`US`)** | `$800` Section 321 duty-free (`19 U.S.C. § 1321`) | **`$0` De Minimis** — global suspension extended by CBP IFR (`2026-06-24`); statutory repeal (`2027-07-01`) | **FOB** value; **`$2.62`** automated informal MPF (`<= $2,500`), **`$7.20`** postal fee, **`0.3464%`** formal MPF (`> $2,500`, min `$32.71` / max `$634.62`) | [US MPF Informal vs Formal Calculator](https://dutymeter.com/us-mpf-informal-vs-formal-entry-calculator/) |
| **European Union (`EU` 27)** | `€150` customs duty exemption (IOSS VAT still due) | **`€3.00` flat duty per distinct HS subheading** (`2026-07-01`, `<= €150`) + **`€2.00` Union Handling Fee** (`2026-11-01`, or **`€0.50`** via EU 3PL warehouse) | **CIF** value; Import VAT (`17%–27%` by Member State) levied on `CIF + Duty + UHF` (`EU VAT Directive Art. 85–86`); `2028-07-01` full ad valorem & uncapped IOSS | [EU €3/HS Multi-HS Calculator](https://dutymeter.com/eu-3-euro-flat-duty-multi-hs-calculator/) |
| **Japan (`JP`)** | `¥10,000` customs value exemption | **60% Personal Retail Valuation** (`<= ¥16,666` retail exempt) **EXCEPT** excluded categories (`HS 61` knitwear, `HS 4202` leather bags, `HS 6403/6404` footwear) | `60%` of retail (personal) or `CIF` (commercial); `1,000 JPY` base truncation & `100 JPY` tax truncation; `10%` JCT (`8%` food/supplements) | [DutyMeter Calculator](https://dutymeter.com/) |

---

## Repository Contents

| File | Description |
| --- | --- |
| [`docs/index.html`](docs/index.html) | Self-contained GitHub Pages open-data reference page ([live docs](https://folkkey.github.io/cross-border-tariff-rules-2026/)) with EU/US/JP rule tables, direct JSON/CSV downloads, and live embedded calculator preview. |
| [`data/eu-2026-ioss-uhf-rules.json`](data/eu-2026-ioss-uhf-rules.json) | EU July 2026 `€3` flat duty per distinct HS subheading, Nov 2026 `€2` direct vs `€0.50` EU warehouse Union Handling Fee, July 2028 uncapped IOSS milestone, all **27 EU Member State 2026 VAT rates**, and 14 curated HS category TARIC MFN rates. |
| [`data/us-2026-section321-mpf-rules.json`](data/us-2026-section321-mpf-rules.json) | US Section 321 suspension & statutory repeal timeline (`EO 14256`, `EO 14324`, `CBP IFR 2026-06-24`, `2027-01-20` postal transition, `2027-07-01` statutory repeal), informal (`$2.62`) vs formal (`0.3464%`, min `$32.71`, max `$634.62`) MPF rules, and 14 curated HS category US base MFN rates. |
| [`data/jp-2026-60-percent-rule.json`](data/jp-2026-60-percent-rule.json) | Japan `¥10,000` de minimis rule, `60%` personal-use retail valuation basis (`¥16,666` ceiling), `1,000 JPY` / `100 JPY` statutory truncation formulas, `10%` / `8%` JCT rates, and the 4 excluded apparel/leather/footwear categories. |
| [`data/hs-chapters-indicative-2026.json`](data/hs-chapters-indicative-2026.json) | Structured 6-market (`US`, `EU`, `JP`, `GB`, `CA`, `AU`) indicative base MFN rates, VAT/JCT treatments, and Japan exemption flags across **14 core e-commerce HS chapters** (explicitly flagged `indicative_estimate: true`). |
| [`snippets/eu-multi-hs-mpf-quickcheck.py`](snippets/eu-multi-hs-mpf-quickcheck.py) | Zero-dependency **Python 3** CLI reading this repo's JSON rulesets to compute EU `€3/HS + €2.00` direct vs `€0.50` EU 3PL UHF (+ cascading VAT) and US `$2.62` informal vs `$32.71+` formal MPF cliff comparisons (`--json` supported). |
| [`snippets/woocommerce-csv-audit-helper.py`](snippets/woocommerce-csv-audit-helper.py) | Zero-dependency **Python 3** CLI to inspect WooCommerce, Shopify & Etsy CSV exports locally, flag missing HS codes / COGS / origin columns & Japan-excluded SKUs before bulk landed-cost simulation. |
| [`snippets/shopify-2026-duty-estimator.liquid`](snippets/shopify-2026-duty-estimator.liquid) | Drop-in Shopify **Custom Liquid** product-page widget dynamically reading `product.price`, `cart.currency.iso_code`, `localization.country.iso_code`, and optional product metafields (`loading="lazy"`, zero blocking JS). |
| [`templates/shopify-products-landed-cost-sample.csv`](templates/shopify-products-landed-cost-sample.csv) | 12-SKU Shopify-native product export CSV (`Handle`, `Title`, `Variant SKU`, `Variant Price`, `Cost per item`, `Country/Region of origin`, `HS (Harmonized System) code`) ready for instant bulk margin simulation. |
| [`templates/woocommerce-products-sample.csv`](templates/woocommerce-products-sample.csv) | 8-SKU WooCommerce-native product export CSV (`ID`, `SKU`, `Name`, `Regular price`, `Sale price`, `Categories`, `Cost`, `Country of origin`, `HS code`) ready for direct drop-in at `/bulk-csv/`. |
| [`templates/etsy-listings-sample.csv`](templates/etsy-listings-sample.csv) | 8-SKU Etsy-native listings export CSV (`SKU`, `TITLE`, `PRICE`, `CURRENCY_CODE`, `TAGS`, `MATERIALS`, `UNIT_COST`, `ORIGIN_COUNTRY`, `HS_CODE`) ready for direct drop-in at `/bulk-csv/`. |

---

## Quick-Check EU Multi-HS + UHF & US CBP MPF Locally (Python 3, Zero Dependencies)

Compute EU `€3.00` per distinct HS subheading + `€2.00` direct vs `€0.50` EU 3PL UHF and US `$2.62` informal vs `$32.71+` formal MPF directly from the repo's JSON files:

```bash
python3 snippets/eu-multi-hs-mpf-quickcheck.py
# Customize EU basket or US formal-entry cliff scenario (or emit --json):
python3 snippets/eu-multi-hs-mpf-quickcheck.py --eu-value 95 --eu-shipping 12 --eu-hs-lines 3 --eu-country DE --us-fob 2550 --json
```

---

## Pre-Audit Shopify / WooCommerce / Etsy CSVs Locally

Before simulating 2026–2027 duties across hundreds or thousands of SKUs, validate your export locally so missing HS codes, stripped leading zeros, or blank COGS columns do not skew DDP margin calculations:

```bash
python3 snippets/woocommerce-csv-audit-helper.py templates/shopify-products-landed-cost-sample.csv --strict
python3 snippets/woocommerce-csv-audit-helper.py templates/woocommerce-products-sample.csv --strict
python3 snippets/woocommerce-csv-audit-helper.py templates/etsy-listings-sample.csv --strict
```

Once your CSV passes the local audit, drop it directly into the **[DutyMeter Bulk CSV Landed Cost Simulator](https://dutymeter.com/bulk-csv/)** — runs **100% client-side in browser RAM** (zero server upload, supports up to 10,000 SKUs) and flags SKUs with negative DDP margin.

---

## Free Embeddable Shopify Product-Page Duty Widget (Custom Liquid)

Reduce international checkout abandonment by showing shoppers live estimated import duty & VAT/JCT directly on your Shopify product page using [`snippets/shopify-2026-duty-estimator.liquid`](snippets/shopify-2026-duty-estimator.liquid) inside a **Custom Liquid** block (`Online Store → Themes → Customize → Product template`):

```liquid
{% assign dm_price = product.selected_or_first_available_variant.price | default: product.price | divided_by: 100.0 %}
{% assign dm_currency = cart.currency.iso_code | default: shop.currency %}
<iframe
  src="https://dutymeter.com/embed/?origin=CN&dest={{ localization.country.iso_code | default: 'US' }}&category=apparel_knit&price={{ dm_price }}&currency={{ dm_currency }}&incoterm=DDP&theme=light"
  title="2026-2027 Import Duty & VAT Estimator"
  style="width:100%;height:620px;border:1px solid #e2e8f0;border-radius:12px;"
  loading="lazy"
></iframe>
```

Customize origin, destination, HS category, theme, and WooCommerce/Webflow embed code at **[https://dutymeter.com/free-duty-widget/](https://dutymeter.com/free-duty-widget/)**.

---

## Free DutyMeter 2026–2027 Calculators, Templates & Platform Tools

- **[Bulk CSV Landed Cost Simulator (`/bulk-csv/`)](https://dutymeter.com/bulk-csv/)** — 100% browser-RAM Shopify, WooCommerce & Etsy 10,000-SKU landed-cost & DDP margin repricing (supplier COGS never leave your device).
- **[EU €3 Flat Duty Multi-HS Calculator (`/eu-3-euro-flat-duty-multi-hs-calculator/`)](https://dutymeter.com/eu-3-euro-flat-duty-multi-hs-calculator/)** — Model multi-HS parcels under €150, €2.00 direct vs €0.50 EU 3PL UHF, and EU-27 cascading import VAT.
- **[US MPF Informal vs Formal Entry Calculator (`/us-mpf-informal-vs-formal-entry-calculator/`)](https://dutymeter.com/us-mpf-informal-vs-formal-entry-calculator/)** — Compare `$2.62` automated informal MPF, `$7.20` postal fee, and the `$32.71–$634.62` formal entry cliff above `$2,500` FOB.
- **[Etsy EU DDP & IOSS Calculator (`/etsy-eu-ddp-calculator/`)](https://dutymeter.com/etsy-eu-ddp-calculator/)** — Estimate Etsy seller net margin after IOSS VAT, €3/HS flat duty, and €2 UHF.
- **[WooCommerce EU IOSS Calculator (`/woocommerce-eu-ioss-calculator/`)](https://dutymeter.com/woocommerce-eu-ioss-calculator/)** — Self-managed WooCommerce DDP/IOSS pricing without merchant-of-record lock-in.
- **[Amazon FBA Landed Cost Calculator (`/amazon-fba-landed-cost-calculator/`)](https://dutymeter.com/amazon-fba-landed-cost-calculator/)** — Model US FBA formal entry (`0.3464%` MPF, `$32.71–$634.62`), HMF (`0.125%` ocean), HTS base MFN, and per-unit DDP landed cost.
- **[2026 Dropshipping Tariff Calculator (`/dropshipping-tariff-calculator-2026/`)](https://dutymeter.com/dropshipping-tariff-calculator-2026/)** — Calculate post-de-minimis AOV survival floors under US `$0` Section 321 + `$2.62` MPF and EU `€3/HS + €2 UHF`.
- **[Fashion & Apparel Import Duty Calculator (`/industries/fashion-apparel-import-duty-calculator/`)](https://dutymeter.com/industries/fashion-apparel-import-duty-calculator/)** — Benchmark HS 61 knitwear & HS 62 woven apparel MFN rates across US, EU, UK, and Japan.
- **[Free Shopify / WooCommerce Duty Widget (`/free-duty-widget/`)](https://dutymeter.com/free-duty-widget/)** — Zero-fee, lazy-loaded iframe & Custom Liquid configurator.
- **[Free 2026 Landed Cost Spreadsheet Template (`/templates/landed-cost-spreadsheet/`)](https://dutymeter.com/templates/landed-cost-spreadsheet/)** — Ready-to-use Excel/Google Sheets & Shopify CSV landed-cost model.

---

## Official Regulatory Citations

- **United States:**
  - `19 U.S.C. § 1321` (Section 321 Administrative Exemptions & Statutory Repeal effective `2027-07-01`)
  - Executive Order 14256 (`2025-05-02`, CN/HK origin) & Executive Order 14324 (`2025-08-29`, global suspension)
  - U.S. Customs and Border Protection (CBP) Interim Final Rule (`2026-06-24`) & Postal Transition (`2027-01-20`)
  - `19 CFR § 24.23` (Merchandise Processing Fee — informal `$2.62` automated / formal `0.3464%`, min `$32.71`, max `$634.62`) & `19 CFR § 24.22(f)` (Dutiable Mail Fee `$7.20`)
  - USITC Harmonized Tariff Schedule (HTS) Base MFN Rates
- **European Union:**
  - Union Customs Code — Regulation (EU) No 952/2013
  - Council Regulation (EC) No 1186/2009 Art. 23 (Legacy `€150` customs duty relief)
  - EU Customs Reform Interim Measure (`2026-07-01` `€3` flat duty per distinct HS subheading; `2026-11-01` `€2` direct / `€0.50` EU warehouse Union Handling Fee; `2028-07-01` Customs Data Hub & uncapped IOSS)
  - EU VAT Directive (2006/112/EC) Art. 85–86 & EU TARIC Database
- **Japan:**
  - Japan Customs Tariff Law Art. 14(18) (`¥10,000` customs value exemption)
  - Japan Customs Guidance `1006_e.htm` (Personal-Use 60% Retail Valuation & Excluded Articles: Knitwear, Leather Goods, Footwear)
  - Japan Consumption Tax Act (`10%` standard / `8%` reduced food & beverages)

---

## Disclaimer

This dataset and accompanying snippets are provided under the MIT License for **informational planning and software estimation (2026–2027 base MFN + statutory flat fees + VAT/JCT)**. All HS chapter tariff tables are explicitly marked `indicative_estimate: true` and do not constitute binding customs rulings, legal, tax, or customs brokerage advice, and do not include origin-specific punitive/reciprocal/anti-dumping/countervailing duties unless explicitly modeled by the consumer. Always verify final declarations against official customs rulings (CBP, EU TARIC, Japan Customs).
