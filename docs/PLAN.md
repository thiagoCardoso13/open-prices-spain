# Open Prices Spain: data quality and coverage report

A pipeline and dashboard that measure how well crowdsourced grocery prices cover Spain:
which chains, provinces and products have data, how fresh it is, and how trustworthy each
record is. Data comes from [Open Prices](https://prices.openfoodfacts.org) (Open Food Facts).

The repository was first called `price-tracker`, after the first idea, and was renamed to `open-prices-spain`. The Python package keeps the old name (`price_tracker`).

## History of the idea (kept on purpose)

1. First idea: price history and drop alerts for Mercadona, Carrefour and Lidl.
2. Mercadona's `robots.txt` has `Disallow: /api`, and Carrefour and Lidl forbid scraping, so
   no supermarket site is scraped.
3. Open Prices looked like 353k Spanish prices. That number was the worldwide total: a filter
   was silently ignored. With the right filter (`location__osm_address_country_code=ES`)
   Spain has **1,220 prices, 1,094 products, 8 products with 3 or more observations**
   (measured 2026-12-03). Price history and drop alerts are not viable.
4. Fuel prices (MINETUR) were the next choice, but the API answered 503 for more than a day.
5. Decision 2026-12-04: use the data that exists and make the gaps the subject.

## Goal

Show data engineering and honest analysis on small, messy, real data: validation,
normalisation, quality flags, coverage metrics, a scheduled pipeline and a dashboard. It is
also useful to the Open Prices community: it shows where contributions are most needed.
Everything must be free and must not require a payment card.

## What the real data looks like (2026-12-03 snapshot)

- 1,220 Spanish records. Chains: Bonpreu 162, Mercadona 149, Supeco 146, Lidl 120,
  Alcampo 87, Carrefour (all banners) about 125, then smaller ones.
- Quality problems found: currencies other than EUR (ADP, USD, PLN, missing), a 995 EUR
  price, 32 records of type CATEGORY (no product), 33 records without a product, 31% of
  products without quantity and unit, 49 discounted prices, no province field (derive it from
  the postcode), a few records without a date.
- Records per year: 2026 461, 2025 439, 2024 263, older 54.

## Architecture

```
Open Prices API -> ingest (Python) -> parse + validate -> quality flags -> coverage metrics
                                                              |
                                              JSON snapshot (web/public/data)
                                                              |
                                                   Next.js dashboard (static)
weekly GitHub Action -> re-run ingest -> commit snapshot -> Vercel redeploys
```

No database: the dataset is small, a versioned JSON snapshot is simpler, free and makes
history visible in git. The core (parsing, units, flags, metrics) is plain Python with no
HTTP or file imports; HTTP and files sit at the edge.

## Quality flags (each record gets zero or more)

`not_eur`, `no_product` (category price or missing product), `no_date`, `no_quantity`,
`unknown_unit`, `price_outlier` (far from the median of comparable records), `discounted`,
`not_supermarket`, `no_location_postcode`. A record is *usable for comparison* when it has no
blocking flag. The report states how many records pass.

## Coverage metrics

- By chain (banners merged: Carrefour Express/Market into Carrefour) and by province.
- By month: contributions over time and freshness (share of records newer than 12 months).
- Products: observations per product, products seen in two or more chains, products with
  three or more observations (the minimum for any history).
- Unit prices (per kg or litre) where quantity and unit allow it.
- "Most needed" list: popular products with a single observation or a single chain.

## Dashboard

Plain Next.js with accessible charts: coverage by chain and province, contributions per
month, quality scorecard with the counts above, the most needed products, a method section
and the Open Food Facts credit and ODbL licence. Every number links to how it is computed.

## Phases

0. Skeleton: Python package, Next.js app, CI. DONE 2026-12-03.
1. Core (pure Python, tested): record parsing, chain mapping, province from postcode, unit
   price, quality flags, coverage metrics. Tests use a small real fixture.
2. Ingestion: polite API client (User-Agent, pagination, retries), full snapshot to JSON,
   tests against recorded responses.
3. Dashboard: read the snapshot, charts, scorecard, most-needed list.
4. Schedule and deploy: weekly GitHub Action commits the snapshot, Vercel deploy. DONE 2026-12-04
   (live at open-prices-spain.vercel.app; the commit path was tested with an aged snapshot).
5. Final: README with method and limits, GIF, portfolio card, LinkedIn entry, Obsidian note,
   post date (tell date and time before scheduling). CV keeps 4 projects.

## Limits to state in the README

Crowdsourced and small: the figures describe contribution, not market prices. No claim is
made about which chain is cheaper.
