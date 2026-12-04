# Open Prices Spain: data quality and coverage report

How well does crowdsourced grocery price data cover Spain? This project reads every Spanish record of [Open Prices](https://prices.openfoodfacts.org) (Open Food Facts), flags the quality problems, and reports coverage by chain, province, month and product, so it is clear what the data can and cannot support.

**Live report:** https://open-prices-spain.vercel.app (rebuilt every Monday)

![Scrolling through the report](docs/demo.gif)

## What it found

On the snapshot of 2026-12-04, Spain has 1,220 prices in Open Prices:

- Only about two thirds (832) can be used to compare unit prices. The rest lack a package size, are category prices with no product, are not in euros, or have an implausible value.
- 1,093 products, of which 1,010 were seen once. Only 7 have three or more observations, so **a price history is not possible**, and only 13 products appear in more than one supermarket chain.
- Coverage is uneven: Barcelona holds about 40% of the records, and one month (November 2025) holds a quarter of the records of the last three years.

The report describes who contributed, not what supermarkets charge. No chain is claimed cheaper.

## Why a coverage report and not a price tracker

I started with price history and drop alerts for Mercadona, Carrefour and Lidl. Three things changed the plan, in this order:

1. The supermarket sites do not allow automated scraping (Mercadona's `robots.txt` disallows `/api`; Carrefour and Lidl forbid it in their terms), so nothing here scrapes a shop.
2. I took Open Prices as the source and first believed it had about 353,000 Spanish prices. That was the worldwide total: the API **silently ignores filters with a wrong name**. With the right filter it has 1,220. The client now checks that every record it receives is from the requested country and stops if not.
3. The Spanish fuel price API, my next choice, answered 503 for more than a day, from my machine and from GitHub Actions alike.

So the project reports on the data that exists. [docs/PLAN.md](docs/PLAN.md) keeps this history.

## How it works

```
Open Prices API -> client (pages, retries) -> parse -> quality flags -> coverage report
                                                                            |
                                                          web/public/data/coverage.json
                                                                            |
                                                           Next.js report (static, Vercel)
weekly GitHub Action -> rebuild the JSON -> commit if it changed -> Vercel redeploys
```

- **Core (`ingest/src/price_tracker`)** is plain Python with no network or file access: parsing, chain mapping (Carrefour Express and Market are one chain; Supeco stays apart), province from postcode (the source has none), unit prices, quality flags and the coverage report. Everything else sits at the edge.
- **Quality flags.** Each record gets zero or more: not in euros, no product, no package size, unknown unit, implausible price (over 100 EUR or not positive), unit-price outlier (log scale, median and MAD), not a supermarket, discounted, no postcode, no date. The first six exclude a record from comparisons; the rest only describe it.
- **Client.** Identifies itself with a User-Agent, reads 100 records per page with a pause, retries 429, 5xx and network errors with doubling waits, never retries a 404, has a page limit, and drops duplicates if pages shift while it reads. If the API answers with nothing, the old snapshot stays.
- **Report (`web`).** Server components only, no client JavaScript. Ranked bars for magnitude, columns for time, one blue hue with gray for what was excluded, light and dark themes, a table view under each chart, and the Open Food Facts credit with the ODbL licence.
- **Refresh.** `.github/workflows/snapshot.yml` runs every Monday, builds the snapshot and commits it only if it changed. No database and no secrets: the data is public and small, so a versioned JSON file is simpler, free, and shows its own history in git.

## Decisions and trade-offs

- **A JSON snapshot instead of a database.** About 15 KB, rebuilt from scratch each run. A database would add accounts and keys for no gain at this size.
- **A conservative outlier rule.** With 1,200 records and wide product variety, a tight rule flags real prices. The rule found none beyond the implausible 995 EUR price already caught by the hard cap, and the report says so.
- **Chains count only at supermarkets.** A first version counted malls and day centres named after a chain, which inflated "products in several chains" from 13 to 25. A test now covers it.
- **Not a price comparison.** Crowdsourced prices differ by date, shop and promotion, and a handful of observations cannot rank chains.

## Run it

```bash
cd ingest
python3.12 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
.venv/bin/ruff check . && .venv/bin/pytest -q
PYTHONPATH=src .venv/bin/python -m price_tracker     # writes web/public/data/coverage.json

cd ../web
npm ci && npm run lint && npm run typecheck && npm test && npm run build && npm start
```

Python 3.12 and Node 22. CI runs both parts on every push.

## Data licence

Price data comes from [Open Prices](https://prices.openfoodfacts.org) and Open Food Facts contributors under the [ODbL](https://opendatacommons.org/licenses/odbl/1-0/). The code is mine.
