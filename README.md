# Price tracker

Price history and drop alerts for groceries in Spain, built on open crowdsourced data from
[Open Prices](https://prices.openfoodfacts.org) (Open Food Facts).

> Work in progress. See [docs/PLAN.md](docs/PLAN.md) for the plan and phases.

## Why Open Prices and not the supermarket sites

The Mercadona web API answers, but its `robots.txt` disallows `/api`, and Carrefour and Lidl
forbid automated scraping. This project does not scrape any supermarket site. Open Prices is an
open API meant to be consumed, at the cost of uneven coverage: the app shows how many
observations back every chart.

## Layout

- `ingest/`: Python package for ingestion, normalisation and drop detection.
- `web/`: Next.js app (search, history, chain comparison, alerts).

## Data licence

Price data is licensed under the [ODbL](https://opendatacommons.org/licenses/odbl/1-0/) and
credited to Open Food Facts contributors.
