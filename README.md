# Cross-Border Tariff Rules 2026–2027 (Open JSON Dataset & Shopify CSV Template)

Machine-readable JSON rulesets and a ready-to-test Shopify product catalog CSV modeling the **2026–2027 global de minimis & low-value parcel tariff overhaul** across the **United States**, **European Union (27 Member States)**, and **Japan**.

Maintained as open data (MIT) from the deterministic rules powering **[DutyMeter](https://dutymeter.com/)** — a 100% browser-local landed cost, import duty, and DDP margin calculator where supplier COGS never leave your device.

---

## 2026–2027 Tariff & De Minimis Quick Comparison

| Jurisdiction | Legacy Rule | 2026–2027 Active Rule | Valuation & Key Fees | Interactive Tool |
| --- | --- | --- | --- | --- |
| **United States (`US`)** | `$800` Section 321 duty-free (`19 U.S.C. § 1321`) | **`$0` De Minimis** — global suspension extended by CBP IFR (`2026-06-24`); statutory repeal (`2027-07-01`) | **FOB** value; **`$2.62`** automated informal MPF (`<= $2,500`), **`$7.20`** postal fee, **`0.3464%`** formal MPF (`> $2,500`, min `$32.71` / max `$634.62`) | [DutyMeter Calculator](https://dutymeter.com/) |
| **European Union (`EU` 27)** | `€150` customs duty exemption (IOSS VAT still due) | **`€3.00` flat duty per distinct HS subheading** (`2026-07-01`, `<= €150`) + **`€2.00` Union Handling Fee** (`2026-11-01`, or **`€0.50`** via EU warehouse) | **CIF** value; Import VAT (`17%–27%` by Member State) levied on `CIF + Duty + UHF` (`EU VAT Directive Art. 85–86`); `2028-07-01` full ad valorem & uncapped IOSS | [DutyMeter Calculator](https://dutymeter.com/) |
| **Japan (`JP`)** | `¥10,000` customs value exemption | **60% Personal Retail Valuation** (`<= ¥16,666` retail exempt) **EXCEPT** excluded categories (`HS 61` knitwear, `HS 4202` leather bags, `HS 6403/6404` footwear) | `60%` of retail (personal) or `CIF` (commercial); `1,000 JPY` base truncation & `100 JPY` tax truncation; `10%` JCT (`8%` food/supplements) | [DutyMeter Calculator](https://dutymeter.com/) |

---

## Repository Contents

| File | Description |
| --- | --- |
| [`data/eu-2026-ioss-uhf-rules.json`](data/eu-2026-ioss-uhf-rules.json) | EU July 2026 `€3` flat duty per distinct HS subheading, Nov 2026 `€2` direct vs `€0.50` EU warehouse Union Handling Fee, July 2028 uncapped IOSS milestone, all **27 EU Member State 2026 VAT rates** (standard, reduced food, reduced book), and 14 curated HS category TARIC MFN rates. |
| [`data/us-2026-section321-mpf-rules.json`](data/us-2026-section321-mpf-rules.json) | US Section 321 suspension & statutory repeal timeline (`EO 14256`, `EO 14324`, `CBP IFR 2026-06-24`, `2027-01-20` postal transition, `2027-07-01` statutory repeal), informal (`$2.62`) vs formal (`0.3464%`, min `$32.71`, max `$634.62`) MPF rules, and 14 curated HS category US base MFN rates. |
| [`data/jp-2026-60-percent-rule.json`](data/jp-2026-60-percent-rule.json) | Japan `¥10,000` de minimis rule, `60%` personal-use retail valuation basis (`¥16,666` ceiling), `1,000 JPY` / `100 JPY` statutory truncation formulas, `10%` / `8%` JCT rates, and the 4 excluded apparel/leather/footwear categories. |
| [`templates/shopify-products-landed-cost-sample.csv`](templates/shopify-products-landed-cost-sample.csv) | 12-SKU Shopify-native product export CSV (`Handle`, `Title`, `Variant SKU`, `Variant Price`, `Cost per item`, `Country/Region of origin`, `HS (Harmonized System) code`) ready for instant bulk margin simulation. |

---

## Test Your Shopify Catalog Locally (Zero Server Upload)

Want to simulate US Section 321 repeal, EU `€3 + €2 UHF`, and Japan `60%` landed cost margins across your entire SKU catalog without uploading supplier COGS to a third-party server?

1. Download [`templates/shopify-products-landed-cost-sample.csv`](templates/shopify-products-landed-cost-sample.csv) (or export Products CSV directly from Shopify Admin).
2. Drop the CSV into the **[DutyMeter Bulk CSV Landed Cost Simulator](https://dutymeter.com/bulk-csv/)** — runs **100% client-side in browser RAM** (zero server upload) and flags SKUs with negative DDP margin.

---

## Free Embeddable Shopify Product-Page Duty Widget (Custom Liquid Teaser)

Reduce international checkout abandonment by showing shoppers live estimated import duty & VAT/JCT directly on your Shopify product page using a **Custom Liquid** block (`Online Store → Themes → Customize → Product template`):

```liquid
{% assign dm_price = product.price | divided_by: 100.0 %}
{% assign dm_currency = cart.currency.iso_code | default: shop.currency %}
<iframe
  src="https://dutymeter.com/embed/?origin=CN&dest=DE&category=apparel_knit&price={{ dm_price }}&currency={{ dm_currency }}&incoterm=IOSS&theme=light"
  title="Import Duty & VAT Estimator"
  style="width:100%;height:420px;border:1px solid #e2e8f0;border-radius:12px;"
  loading="lazy"
></iframe>
```

Customize origin, destination, HS category, theme, and WooCommerce/Webflow embed code at **[https://dutymeter.com/free-duty-widget/](https://dutymeter.com/free-duty-widget/)**.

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

This dataset is provided under the MIT License for **informational planning and software estimation (2026–2027 base MFN + statutory flat fees + VAT/JCT)**. It does not constitute legal, tax, or customs brokerage advice, and does not include origin-specific punitive/reciprocal/anti-dumping/countervailing duties unless explicitly modeled by the consumer. Always verify final declarations against official customs rulings (CBP, EU TARIC, Japan Customs).
