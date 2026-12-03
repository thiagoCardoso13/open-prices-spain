# Price tracker: plan

Price history and drop alerts for groceries in Spain, built on open crowdsourced data.
Pick a product, see how its price moved in each supermarket chain (Mercadona, Carrefour,
Lidl and others), compare chains, and get an email when the price drops.

## Goal

Show data engineering plus a web front end on real, messy data: incremental ingestion,
normalisation, a time series store, drop detection and a small Next.js app. Everything
must be free and must not require a payment card.

## Data source and ethics

Source: **Open Prices** (Open Food Facts), `prices.openfoodfacts.org/api/v1`. It is an open
API meant to be consumed, with about 350k price records for Spain (checked 2026-12-03).

Decision log:

- The Mercadona web API answers, but `tienda.mercadona.es/robots.txt` has `Disallow: /api`,
  and Carrefour and Lidl forbid automated scraping. The project does **not** scrape any
  supermarket site. This choice is explained in the README.
- Open Prices is crowdsourced: coverage is uneven and some chains have few points. The UI
  shows how many observations back every chart and hides series that are too thin. The
  README states this limit plainly.
- Be a good client: identify with a descriptive User-Agent, paginate politely, cache,
  and ingest incrementally (only prices newer than the last run).
- Data is licensed ODbL: the app credits Open Food Facts and links the licence.

## Architecture

```
Open Prices API -> ingest (Python) -> normalise -> Postgres (Neon)
                                          |
                          drop detector -> alerts table -> email (Resend)
                                          |
                          Next.js app (search, history chart, chain comparison)
```

The core (normalisation, unit prices, outlier filter, drop rules) is plain Python with no
HTTP or database imports, so tests are fast. HTTP and storage sit behind small interfaces.

## Stack

- Ingestion and analysis: Python 3.12, httpx, SQLAlchemy or psycopg, pytest, ruff.
- Database: Neon Postgres (free), local Postgres for tests.
- Web: Next.js (App Router, TypeScript strict) on Vercel, a chart library with accessible
  output.
- Schedule: GitHub Actions daily cron runs the ingestion.
- Email: Resend, as in salon-booking (account still to create).

## Normalisation rules (the interesting part)

- Keep only EUR, Spain, supermarket locations; map brand names to a chain
  (Mercadona, Carrefour, Lidl, Dia, Alcampo, ...).
- Unit price: convert to price per kg or per litre from product quantity and unit;
  skip records where the unit is unknown instead of guessing.
- Discount flag: keep the original price and the discounted price, never mix them in one series.
- Outliers: drop prices far from the product's median (typos, wrong unit), logged and counted.
- Dedup: one price per product, chain and day (median if several).

## Alerts

A user watches a product (optionally one chain) with a threshold: any drop, or at least X%
below the 30-day median. Evaluation runs after each ingestion. Emails contain only the
product, old and new price and a link. No accounts: the alert link carries a token to
confirm and to unsubscribe. Privacy: store only email, watch rules and tokens; state it in
the README; the repo never contains real addresses or keys.

## Phases

0. Skeleton: Python package, Next.js app, CI (ruff, pytest, lint, typecheck, build).
1. Core: normalisation, unit prices, outliers, dedup, drop rules, with tests and property-style
   checks on synthetic data.
2. Ingestion: Open Prices client, incremental runs, store, migrations, tests against recorded
   responses and a local Postgres.
3. Web read side: product search, history chart, chain comparison, observation counts, credit
   and licence footer.
4. Alerts: watch form, confirm and unsubscribe tokens, evaluation job, email.
5. Schedule and deploy: GitHub Actions cron, Neon, Vercel, first real run, check cron logs.
6. Final: README with architecture and trade-offs, GIF, portfolio card, LinkedIn entry,
   Obsidian note, post date (tell date and time before scheduling). CV keeps 4 projects.

## Open questions for phase 0

- Which Python version CI uses (3.12) and how the repo splits `ingest/` and `web/`.
- Whether the first release needs a seed dataset committed for demos (small, ODbL credited).
