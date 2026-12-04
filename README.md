# Open Prices Spain: data quality and coverage report

How well does crowdsourced grocery price data cover Spain? This project ingests the Spanish
records of [Open Prices](https://prices.openfoodfacts.org) (Open Food Facts), flags data quality
problems, and reports coverage by chain, province, month and product.

> Work in progress. See [docs/PLAN.md](docs/PLAN.md) for the plan, phases and how the idea
> changed (the repo name `price-tracker` comes from the first idea).

## Why a coverage report and not a price tracker

I started with price history and drop alerts for Mercadona, Carrefour and Lidl. The supermarket
sites do not allow automated scraping (Mercadona's `robots.txt` disallows `/api`), so I switched
to Open Prices. Measured on 2026-12-03, Spain has 1,220 prices and only 8 products with three or
more observations, so a price history is not possible. The honest, useful result is a report on
what the data covers and where it is thin.

## Layout

- `ingest/`: Python package for parsing, quality flags and coverage metrics.
- `web/`: Next.js dashboard.

## Data licence

Price data is licensed under the [ODbL](https://opendatacommons.org/licenses/odbl/1-0/) and
credited to Open Food Facts contributors.
