# Cross-Border Tariff Rules 2026–2027 (Open JSON Dataset, CSV Templates & Python CLI Helpers)

<p>
  <a href="https://dutymeter.com/ioss-calculator/"><img src="https://dutymeter.com/badges/eu-2026-rules.svg" alt="EU 2026 Tariff Rules (€3/HS + €2 UHF)" /></a>
  <a href="https://dutymeter.com/us-section-321-calculator/"><img src="https://dutymeter.com/badges/us-sec321-2026.svg" alt="US Section 321 Repeal & CBP MPF 2026" /></a>
  <a href="https://dutymeter.com/"><img src="https://dutymeter.com/badges/dutymeter-powered.svg" alt="Powered by DutyMeter" /></a>
</p>

> **Live Open-Data Reference & Interactive Preview:** [https://folkkey.github.io/cross-border-tariff-rules-2026/](https://folkkey.github.io/cross-border-tariff-rules-2026/)

Machine-readable JSON rulesets, native **Shopify / WooCommerce / Etsy** product catalog CSV templates, zero-dependency **Python 3** calculators & pre-audit helpers, and a drop-in **Shopify Custom Liquid** duty widget snippet modeling the **2026–2027 global de minimis & low-value parcel tariff rules** across the **Big-6 Cross-Border E-Commerce Markets**: **United States**, **European Union (27 Member States)**, **United Kingdom**, **Canada**, **Australia**, and **Japan**.

Maintained as open data (MIT) from the deterministic rules powering **[DutyMeter](https://dutymeter.com/)** — a 100% browser-local landed cost, import duty, and DDP margin calculator where supplier COGS never leave your device.

---

## Big-6 Markets 2026–2027 Tariff & De Minimis Quick Comparison

| Jurisdiction | Duty De Minimis / Active Rule | VAT / GST / JCT Rule | Valuation & Key Border Cliffs | Interactive Calculator |
| --- | --- | --- | --- | --- |
| **United States (`US`)** | **`$0` De Minimis** — Section 321 (`$800`) suspended globally (`EO 14324`, `CBP IFR 2026-06-24`); statutory repeal `2027-07-01` | No federal import VAT (destination state sales tax separate) | **FOB** value; **FY2027 MPF (`91 FR 48398`):** **`$2.77`** automated informal (`<= $2,500`), **`$7.61`** dutiable mail (`19 CFR § 24.22(f)`), **`0.3464%`** formal MPF (`> $2,500`, or `> $250` w/ Sec 301/232: min **`$34.58`** / max **`$670.86`**) + `$65` SEB + `0.125%` Ocean HMF (`> $3.00`) | [US MPF Informal vs Formal Calculator](https://dutymeter.com/us-mpf-informal-vs-formal-entry-calculator/) |
| **European Union (`EU` 27)** | **`€3.00` flat duty per distinct HS subheading** (`2026-07-01`, `<= €150`) + **`€2.00` Union Handling Fee** (`2026-11-01`, or **`€0.50`** via EU 3PL warehouse) | Import VAT (`17%–27%` across 27 Member States) on `CIF + Duty + UHF` (`EU VAT Directive Art. 85–86`) | **CIF** value; `> €150` triggers full TARIC ad valorem duty; `2028-07-01` uncapped IOSS & full ad valorem | [EU €3/HS Multi-HS Calculator](https://dutymeter.com/eu-3-euro-flat-duty-multi-hs-calculator/) |
| **United Kingdom (`GB`)** | **`£135` Intrinsic Goods Cliff** — `£0` customs duty `<= £135`; UK Global Tariff (UKGT) MFN applies on full CIF `> £135` | **`20%` UK VAT** (`0%` books/food): collected at **checkout** for `<= £135` B2C (HMRC VAT reg; **EU IOSS does not apply**), or at border on `CIF + Duty` `> £135` | **CIF** value for duty (`> £135`); typical DAP carrier clearance fee `£12` courier / `£8` postal above `£135` | [UK £135 Duty & VAT Calculator](https://dutymeter.com/uk-import-duty-vat-135-gbp-calculator/) |
| **Canada (`CA`)** | **CIRO `CAD $20`** general exemption; **USMCA/CUSMA Courier** from `US/MX`: **`CAD $150`** duty-free | **`5%` Federal GST** on `FOB + Duty` (provincial PST/HST up to `15%` varies); exempt `<= CAD $20` general or **`<= CAD $40`** USMCA courier | **FOB** value; **postal shipments do NOT qualify** for CAD `$40/$150` USMCA courier remission; DAP brokerage `~CA$15` courier / `CA$9.95` postal | [Canada Import Duty & GST Calculator](https://dutymeter.com/canada-import-duty-gst-calculator/) |
| **Australia (`AU`)** | **`AUD $1,000` FOB** customs duty exemption; `> AUD $1,000` requires Full Import Declaration (FID) + ABF IPC | **`10%` Australia GST** on `CIF + Duty` — applies **even `<= AUD $1,000`** under **LVIG** when overseas merchant turnover `>= AUD $75,000/yr` | Duty on **FOB**, GST on **CIF + Duty**; broad 0% FTA access `> AUD $1,000` (AUSFTA, ChAFTA, CPTPP, AI-ECTA, KAFTA with CoO) | [Australia AUD $1,000 Duty & GST Calculator](https://dutymeter.com/australia-import-duty-gst-1000-aud-calculator/) |
| **Japan (`JP`)** | **`¥10,000` customs value exemption** (`60%` personal retail valuation = **`¥16,666`** retail ceiling) **EXCEPT** `HS 61` knitwear, `HS 4202` leather bags & `HS 6403/6404` footwear | **`10%` JCT** (`8%` food/supplements) with statutory `1,000 JPY` base & `100 JPY` tax truncation | `60%` of retail (personal) or `CIF` (commercial); excluded apparel/leather/footwear taxed from `¥1` | [DutyMeter Calculator](https://dutymeter.com/) |

> **Sourcing China+1 across CN, VN, IN, MX, KR & BD?** Compare per-unit and annual batch tariff savings into all Big-6 markets with the **[Supplier Origin Tariff Comparator (`/supplier-origin-tariff-comparison/`)](https://dutymeter.com/supplier-origin-tariff-comparison/)** or run `snippets/origin-tariff-compare.py` locally.

---

## Repository Contents

| File | Description |
| --- | --- |
| [`docs/index.html`](docs/index.html) | Self-contained GitHub Pages open-data hub ([live docs](https://folkkey.github.io/cross-border-tariff-rules-2026/)) with Big-6 market rule tables, UK/CA/AU cliffs, China+1 comparison, direct JSON/CSV downloads, and live embedded calculator preview. |
| [`data/shock-index-2026.csv`](data/shock-index-2026.csv) | **NEW (`v2026.12.23`, CC-BY-4.0):** 50 high-volume e-commerce HS6 categories ranked by 2026–2027 US (FY2027 `$2.77` MPF + Sec 301) and EU (`€3/HS + €2 UHF + VAT`) landed-cost shock. Interactive edition: [dutymeter.com/shock-index-2026/](https://dutymeter.com/shock-index-2026/). |
| [`data/2026-tariff-rules.json`](data/2026-tariff-rules.json) | **NEW (`v2026.12.23`):** Unified machine-readable 2026–2027 ruleset (FY2027 US MPF `$2.77 / $7.61 / $34.58–$670.86`, Romania `21%` VAT, Finland `13.5%` reduced VAT, Bulgaria `EUR`, EU CBAM Annex I, UK `£135` PVA, JP 2-step JCT). |
| [`data/fx-latest.json`](data/fx-latest.json) | Latest ECB EUR-base 30-currency FX snapshot (`2026-12-21`, `0` BGN), synced from [data.dutymeter.com/fx-latest.json](https://data.dutymeter.com/fx-latest.json). |
| [`data/eu-2026-ioss-uhf-rules.json`](data/eu-2026-ioss-uhf-rules.json) | EU July 2026 `€3` flat duty per distinct HS subheading, Nov 2026 `€2` direct vs `€0.50` EU warehouse Union Handling Fee, July 2028 uncapped IOSS milestone, all **27 EU Member State 2026 VAT rates**, and 14 curated HS category TARIC MFN rates. |
| [`data/us-2026-section321-mpf-rules.json`](data/us-2026-section321-mpf-rules.json) | US Section 321 suspension & statutory repeal timeline (`EO 14256`, `EO 14324`, `CBP IFR 2026-06-24`, `2027-01-20` postal transition, `2027-07-01` statutory repeal), informal (`$2.62`) vs formal (`0.3464%`, min `$32.71`, max `$634.62`) MPF rules, and 14 curated HS category US base MFN rates. |
| [`data/uk-ca-au-thresholds-2026.json`](data/uk-ca-au-thresholds-2026.json) | Deterministic 2026 rules for **UK (`GB` £135 HMRC VAT/UKGT cliff)**, **Canada (`CA` CBSA CAD $20 general & USMCA/CUSMA CAD $40/$150 courier remission)**, and **Australia (`AU` AUD $1,000 LVIG 10% GST & AUD $75k vendor registration threshold)**, plus ECB fallback FX snapshot & FTA preferences. |
| [`data/jp-2026-60-percent-rule.json`](data/jp-2026-60-percent-rule.json) | Japan `¥10,000` de minimis rule, `60%` personal-use retail valuation basis (`¥16,666` ceiling), `1,000 JPY` / `100 JPY` statutory truncation formulas, `10%` / `8%` JCT rates, and the 4 excluded apparel/leather/footwear categories. |
| [`data/hs-chapters-indicative-2026.json`](data/hs-chapters-indicative-2026.json) | Structured 6-market (`US`, `EU`, `JP`, `GB`, `CA`, `AU`) indicative base MFN rates, VAT/JCT treatments, and Japan exemption flags across **14 core e-commerce HS chapters** (explicitly flagged `indicative_estimate: true`). |
| [`snippets/origin-tariff-compare.py`](snippets/origin-tariff-compare.py) | Zero-dependency **Python 3** China+1 CLI comparing **`CN`, `VN`, `IN`, `MX`, `KR`, `BD`** sourcing into **`US`, `EU`, `UK`, `CA`, `AU`, `JP`** using this repo's JSON datasets (`--json` & `--no-fta` supported). |
| [`snippets/eu-multi-hs-mpf-quickcheck.py`](snippets/eu-multi-hs-mpf-quickcheck.py) | Zero-dependency **Python 3** CLI reading this repo's JSON rulesets to compute EU `€3/HS + €2.00` direct vs `€0.50` EU 3PL UHF (+ cascading VAT) and US `$2.62` informal vs `$32.71+` formal MPF cliff comparisons (`--json` supported). |
| [`snippets/woocommerce-csv-audit-helper.py`](snippets/woocommerce-csv-audit-helper.py) | Zero-dependency **Python 3** CLI to inspect WooCommerce, Shopify & Etsy CSV exports locally, flag missing HS codes / COGS / origin columns & Japan-excluded SKUs before bulk landed-cost simulation. |
| [`snippets/shopify-2026-duty-estimator.liquid`](snippets/shopify-2026-duty-estimator.liquid) | Drop-in Shopify **Custom Liquid** product-page widget dynamically reading `product.price`, `cart.currency.iso_code`, `localization.country.iso_code`, and optional product metafields (`loading="lazy"`, zero blocking JS). |
| [`templates/shopify-products-landed-cost-sample.csv`](templates/shopify-products-landed-cost-sample.csv) | 12-SKU Shopify-native product export CSV (`Handle`, `Title`, `Variant SKU`, `Variant Price`, `Cost per item`, `Country/Region of origin`, `HS (Harmonized System) code`) ready for instant bulk margin simulation. |
| [`templates/woocommerce-products-sample.csv`](templates/woocommerce-products-sample.csv) | 8-SKU WooCommerce-native product export CSV (`ID`, `SKU`, `Name`, `Regular price`, `Sale price`, `Categories`, `Cost`, `Country of origin`, `HS code`) ready for direct drop-in at `/bulk-csv/`. |
| [`templates/etsy-listings-sample.csv`](templates/etsy-listings-sample.csv) | 8-SKU Etsy-native listings export CSV (`SKU`, `TITLE`, `PRICE`, `CURRENCY_CODE`, `TAGS`, `MATERIALS`, `UNIT_COST`, `ORIGIN_COUNTRY`, `HS_CODE`) ready for direct drop-in at `/bulk-csv/`. |

---

## Compare China+1 Supplier Origins Locally (Python 3, Zero Dependencies)

Rank landed cost and annual tariff savings across **China (`CN`), Vietnam (`VN`), India (`IN`), Mexico (`MX`), South Korea (`KR`), and Bangladesh (`BD`)** into any Big-6 destination market directly from the repo's JSON datasets:

```bash
# Default: Woven Apparel (HS 6205) into US ($45 + $8 freight, 25% CN Sec 301, 1,000 units/yr)
python3 snippets/origin-tariff-compare.py

# EU formal B2B entry (> €150) into Germany comparing EVFTA / EBA / EU-KR vs China MFN:
python3 snippets/origin-tariff-compare.py --dest DE --category apparel_woven --price 220 --shipping 22 --currency EUR --annual-units 500

# UK > £135 UKGT cliff or Canada sneakers (CUSMA/CPTPP vs China MFN) with --json output:
python3 snippets/origin-tariff-compare.py --dest UK --price 140 --shipping 15 --currency GBP
python3 snippets/origin-tariff-compare.py --dest CA --category sneakers_textile --price 85 --shipping 12 --currency USD --json
```

Run side-by-side interactive browser comparisons (with Markdown export & zero COGS upload) at **[https://dutymeter.com/supplier-origin-tariff-comparison/](https://dutymeter.com/supplier-origin-tariff-comparison/)**.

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

## Interactive 2026 Tools & Multilingual HS Finders

Every tool below runs **100% client-side in browser RAM** (zero account signup, zero COGS upload, deterministic 2026–2027 formulas) — plus machine-readable LLM/MCP endpoints for AI workflows:

- **[Interactive HS Code Product & Chapter Finder — 340+ SKUs (`/hs-code-chapter-finder/`)](https://dutymeter.com/hs-code-chapter-finder/)** — Instant product-name & HS-prefix lookup with Big-6 MFN rates and 2026 rule flags (`EU €3/HS`, `US Sec 301`, `JP ¥10k/60% Excluded`).
  - **Multilingual Native HS Finders:** [Deutsch (`/de/hs-code-finder/`)](https://dutymeter.com/de/hs-code-finder/) · [Français (`/fr/recherche-code-hs/`)](https://dutymeter.com/fr/recherche-code-hs/) · [Español (`/es/buscador-codigo-hs/`)](https://dutymeter.com/es/buscador-codigo-hs/) · [日本語 (`/ja/hs-code-finder/`)](https://dutymeter.com/ja/hs-code-finder/)
- **[Global 32-Market De Minimis Thresholds Matrix 2026 (`/de-minimis-thresholds-2026/`)](https://dutymeter.com/de-minimis-thresholds-2026/)** — Filterable 2026 duty & VAT/GST thresholds across US, EU-27, UK, CA, AU, JP & more (also exposed as raw JSON at [`/data/de-minimis-32-markets.json`](https://dutymeter.com/data/de-minimis-32-markets.json)).
- **[Tariff Repricing & Margin Recovery Calculator (`/tariff-repricing-margin-calculator/`)](https://dutymeter.com/tariff-repricing-margin-calculator/)** — Compute exact DDP retail price increases and break-even CPA recovery under 2026 US Sec 321 & EU €3+€2 UHF shocks.
- **[Air vs. Sea Freight Landed Cost Calculator (`/air-vs-sea-freight-landed-cost-calculator/`)](https://dutymeter.com/air-vs-sea-freight-landed-cost-calculator/)** — Compare express air courier vs. ocean LCL/FCL landed cost including CIF VAT cascading, US formal MPF (`0.3464%`) & HMF (`0.125%`).
- **[Incoterms 2026 Cost-Split Calculator (`/incoterms-2026-cost-split-calculator/`)](https://dutymeter.com/incoterms-2026-cost-split-calculator/)** — Model EXW, FOB, CIF, DAP, and DDP buyer/seller cost obligations across 2026 customs cliffs.
- **[Zero-Install Streamable-HTTP Remote MCP (`https://api.novaerp.vn/mcp/dutymeter`)](https://api.novaerp.vn/mcp/dutymeter)** & **[`dutymeter-mcp` v1.1.1 on PyPI](https://pypi.org/project/dutymeter-mcp/1.1.1/)** ([Glama Connector](https://glama.ai/mcp/connectors/io.github.folkkey/dutymeter-mcp)) — Connect deterministic 2026–2027 tariff calculation directly into Claude Code, Cursor, Windsurf, or VS Code Copilot with zero local install (`{"type": "streamable-http", "url": "https://api.novaerp.vn/mcp/dutymeter"}`) or offline via `uvx dutymeter-mcp`.
- **[GitHub Action: `folkkey/dutymeter-tariff-audit-action@v1`](https://github.com/folkkey/dutymeter-tariff-audit-action)** — Automated CI/CD pull-request tariff & DDP gross-margin gate for Shopify, WooCommerce & ERP product CSV catalogs.
- **[Multilingual Commercial Invoice & DDP Quote PDF Builders (Browser-RAM)](https://dutymeter.com/commercial-invoice-generator/)** — Generate customs-ready HS6/IOSS/EORI commercial invoices in English, **[日本語 コマーシャルインボイス作成 (`/ja/commercial-invoice-generator/`)](https://dutymeter.com/ja/commercial-invoice-generator/)**, and **[Deutsch Handelsrechnung Generator (`/de/handelsrechnung-generator/`)](https://dutymeter.com/de/handelsrechnung-generator/)**.

---

## Free DutyMeter 2026–2027 Calculators, Templates & Platform Tools

- **[Supplier Origin Tariff Comparator (`/supplier-origin-tariff-comparison/`)](https://dutymeter.com/supplier-origin-tariff-comparison/)** — Compare China (`CN`) vs Vietnam (`VN`), India (`IN`), Mexico (`MX`), South Korea (`KR`), and Bangladesh (`BD`) across Big-6 markets with Sec 301 & FTA CoO toggles.
- **[Bulk CSV Landed Cost Simulator (`/bulk-csv/`)](https://dutymeter.com/bulk-csv/)** — 100% browser-RAM Shopify, WooCommerce & Etsy 10,000-SKU landed-cost & DDP margin repricing (supplier COGS never leave your device).
- **[UK £135 Import Duty & VAT Calculator (`/uk-import-duty-vat-135-gbp-calculator/`)](https://dutymeter.com/uk-import-duty-vat-135-gbp-calculator/)** — Model HMRC `<= £135` checkout VAT vs `> £135` UK Global Tariff CIF duty, border VAT & DAP courier fees.
- **[Canada Import Duty & GST Calculator (`/canada-import-duty-gst-calculator/`)](https://dutymeter.com/canada-import-duty-gst-calculator/)** — Compare CBSA `CAD $20` general CIRO vs USMCA/CUSMA `CAD $40` GST & `CAD $150` courier duty remission.
- **[Australia AUD $1,000 Duty & GST Calculator (`/australia-import-duty-gst-1000-aud-calculator/`)](https://dutymeter.com/australia-import-duty-gst-1000-aud-calculator/)** — Model ABF `AUD $1,000` duty cliff, `10%` LVIG GST (`AUD $75k` registration threshold), and Full Import Declaration costs.
- **[EU €3 Flat Duty Multi-HS Calculator (`/eu-3-euro-flat-duty-multi-hs-calculator/`)](https://dutymeter.com/eu-3-euro-flat-duty-multi-hs-calculator/)** — Model multi-HS parcels under €150, €2.00 direct vs €0.50 EU 3PL UHF, and EU-27 cascading import VAT.
- **[US MPF Informal vs Formal Entry Calculator (`/us-mpf-informal-vs-formal-entry-calculator/`)](https://dutymeter.com/us-mpf-informal-vs-formal-entry-calculator/)** — Compare `$2.62` automated informal MPF, `$7.20` postal fee, and the `$32.71–$634.62` formal entry cliff above `$2,500` FOB.
- **[Etsy EU DDP & IOSS Calculator (`/etsy-eu-ddp-calculator/`)](https://dutymeter.com/etsy-eu-ddp-calculator/)** — Estimate Etsy seller net margin after IOSS VAT, €3/HS flat duty, and €2 UHF.
- **[WooCommerce EU IOSS Calculator (`/woocommerce-eu-ioss-calculator/`)](https://dutymeter.com/woocommerce-eu-ioss-calculator/)** — Self-managed WooCommerce DDP/IOSS pricing without merchant-of-record lock-in.
- **[Amazon FBA Landed Cost Calculator (`/amazon-fba-landed-cost-calculator/`)](https://dutymeter.com/amazon-fba-landed-cost-calculator/)** — Model US FBA formal entry (`0.3464%` MPF, `$32.71–$634.62`), HMF (`0.125%` ocean), HTS base MFN, and per-unit DDP landed cost.
- **[2026 Dropshipping Tariff Calculator (`/dropshipping-tariff-calculator-2026/`)](https://dutymeter.com/dropshipping-tariff-calculator-2026/)** — Calculate post-de-minimis AOV survival floors under US `$0` Section 321 + `$2.62` MPF and EU `€3/HS + €2 UHF`.
- **[US Luxury Watch & Jewelry Import Duty Calculator (`/watches-jewelry-import-duty-calculator/`)](https://dutymeter.com/watches-jewelry-import-duty-calculator/)** — Model multi-component HTS Chapter 91 watch worksheet duties (movement, case, strap/bracelet, battery) & Chapter 71 precious-metal jewelry tariffs under `$0` Section 321 + CBP MPF.
- **[Japan Sneakers & Leather Footwear Import Duty Calculator (`/ja/sneakers-leather-shoes-import-duty-calculator/`)](https://dutymeter.com/ja/sneakers-leather-shoes-import-duty-calculator/)** — Model Japan Customs `HS 6403/6404` excluded leather footwear (`30%` or `¥4,300/pair` whichever is higher) & `¥10,000` de minimis disqualifications in native Japanese.
- **[Japan Luxury Brand Bag & Watch Import Duty Calculator (`/ja/brand-bag-watch-import-duty-calculator/`)](https://dutymeter.com/ja/brand-bag-watch-import-duty-calculator/)** — Compare `HS 4202` leather handbags (`8%–16%`, excluded from `¥10,000` waiver) vs `HS 9101/9102` wristwatches (`0%` MFN duty + `10%` JCT on `60%` personal retail value).
- **[Japanese Commercial Invoice & DDP PDF Generator (`/ja/commercial-invoice-generator/`)](https://dutymeter.com/ja/commercial-invoice-generator/)** & **[German Handelsrechnung PDF Generator (`/de/handelsrechnung-generator/`)](https://dutymeter.com/de/handelsrechnung-generator/)** — Instant client-side customs invoice builders for JP/DE cross-border merchants.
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
- **United Kingdom:**
  - HMRC VAT and Overseas Goods Sold Directly to Customers in the UK (`<= £135` checkout VAT collection, effective `2021-01-01`)
  - UK Global Tariff (UKGT) Schedule & UK DCTS
- **Canada:**
  - Canada Customs Tariff & Courier Imports Remission Order (CIRO — `CAD $20` general; `CAD $40` tax / `CAD $150` duty for USMCA/CUSMA express couriers, effective `2020-07-01`)
- **Australia:**
  - Australian Customs Tariff Act (`AUD $1,000` duty threshold & Full Import Declaration rules)
  - ATO / ABF Low Value Imported Goods (LVIG) `10%` GST rules (`AUD $75,000` overseas vendor turnover registration threshold, effective `2018-07-01`)
- **Japan:**
  - Japan Customs Tariff Law Art. 14(18) (`¥10,000` customs value exemption)
  - Japan Customs Guidance `1006_e.htm` (Personal-Use 60% Retail Valuation & Excluded Articles: Knitwear, Leather Goods, Footwear)
  - Japan Consumption Tax Act (`10%` standard / `8%` reduced food & beverages)

---

## Disclaimer

This dataset and accompanying snippets are provided under the MIT License for **informational planning and software estimation (2026–2027 base MFN + statutory flat fees + VAT/GST/JCT)**. All HS chapter tariff tables are explicitly marked `indicative_estimate: true` and do not constitute binding customs rulings, legal, tax, or customs brokerage advice, and do not include origin-specific punitive/reciprocal/anti-dumping/countervailing duties unless explicitly modeled by the consumer. Always verify final declarations against official customs schedules (CBP, EU TARIC, HMRC, CBSA, ABF, Japan Customs).
