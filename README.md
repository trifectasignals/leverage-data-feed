# Trifecta Leveraged Funds Positioning — Free JSON Feed

The **Trifecta Leveraged Funds Positioning** feed publishes the CFTC's
weekly leveraged funds positioning in S&P 500 and Nasdaq-100 index
futures — **net** exposure (longs minus shorts) and **gross** exposure
(longs plus shorts), each as a percent of open interest — as two JSON
files, one per contract, with the full weekly history back to June
2006. The source is the **CFTC Commitments of Traders**, Traders in
Financial Futures report, leveraged funds category, futures only. The
data is presented, with charts, on the Leveraged Funds Positioning
page at **https://trifectasignals.com/leverage**. All Trifecta feeds
are documented together on the [API page](https://trifectasignals.com/api).

![Trifecta Leveraged Funds Positioning — headline readings card](preview.png)

## What the feed is

Leveraged funds are the CFTC's Traders in Financial Futures category
for hedge funds, commodity trading advisors, commodity pool operators
and unregistered funds. Every week the CFTC counts their futures
positions as of Tuesday's close and publishes the totals on Friday.
Two numbers per contract tell the story, and this feed always carries
both:

| Number | What it says |
| --- | --- |
| Net (% of open interest) | The direction of the bet: longs minus shorts, scaled by the size of the market. |
| Gross (% of open interest) | The size of the book: longs plus shorts. Deleveraging shows up here first — when funds cut risk, gross falls. |

The category runs structurally net short index futures — net short in
96% of weeks in the S&P 500 contract since 2006 — because index
futures are the standard hedge against long books held elsewhere.
Each reading therefore also carries its **trailing 5-year
percentile**: where this week's net sits against its own recent
history. Read the percentile, not the level.

This is public CFTC futures positioning. It is **not**
prime-brokerage leverage: the percentages the banks publish describe
cash equity books as a share of fund equity, a different population
with a different denominator, and the levels are never comparable.
What can be compared is direction over time.

## The feeds

```
GET https://trifectasignals.com/leverage-sp500.json
GET https://trifectasignals.com/leverage-nasdaq100.json
```

Plain JSON over HTTPS, no key, no signup. The files are rebuilt every
week after the CFTC's Friday release (positions as of Tuesday,
published Friday at 3:30 PM ET, so the freshest reading is always
about three days old).

Snapshots of both feeds are committed in this repository as
[`leverage-sp500.json`](leverage-sp500.json) and
[`leverage-nasdaq100.json`](leverage-nasdaq100.json) and refreshed by
a scheduled workflow. The live endpoints above are the source of
truth.

## The API

The latest readings and windowed history are also served as a JSON
API over the same published data:

```
GET https://trifectasignals.com/api/leverage
GET https://trifectasignals.com/api/leverage/history?contract=sp500&from=2026-01-01&order=desc&limit=10
```

| Parameter | Values | Notes |
| --- | --- | --- |
| `contract` | `sp500` or `nasdaq100` | Required on the history route. |
| `from` | `YYYY-MM-DD` | First report date to include. |
| `to` | `YYYY-MM-DD` | Last report date to include. |
| `limit` | 1 – 10,000 | Applied after ordering. |
| `order` | `asc` (default) or `desc` | Oldest or newest first. |

An invalid parameter value answers with a 400 JSON error naming the
parameter; unknown subpaths answer 404 JSON. Responses carry
`Access-Control-Allow-Origin: *` and a five-minute cache. The
endpoints are specified in [`openapi.yaml`](openapi.yaml).

### Fields

Top level (each feed file):

| Field | Type | Description |
| --- | --- | --- |
| `series` | string | Feed name, e.g. `"CFTC Leveraged Funds Positioning — E-mini S&P 500"`. |
| `source` | string | `"CFTC Commitments of Traders, Traders in Financial Futures, futures only"`. |
| `source_dataset` | string | The CFTC Public Reporting Environment dataset the report is published in. |
| `cadence` | string | `"Weekly; positions as of Tuesday close"`. |
| `publication_lag` | string | When the report publishes relative to the as-of date. |
| `category_definition` | string | What the leveraged funds category covers, in the feed's own words. |
| `fields` | object | A one-line description of every reading field. |
| `generated` | string | The date the file was generated (`YYYY-MM-DD`). |
| `contract` | object | The futures contract: `name` and `cftc_contract_market_code`. |
| `coverage` | object | `first_reading`, `last_reading` and the `readings` count. |
| `readings` | array | The weekly readings, oldest first. |

Each entry in `readings`:

| Field | Type | Description |
| --- | --- | --- |
| `date` | string | Report date — the Tuesday the positions are as of (`YYYY-MM-DD`). |
| `net_pct_oi` | number | Net contracts (long minus short) as a signed percent of total open interest. |
| `gross_pct_oi` | number | Gross contracts (long plus short, spreading excluded) as a percent of total open interest. |
| `net_contracts` | number | Net contracts, long minus short. |
| `pctile_5y` | number or null | Percentile rank of `net_pct_oi` within the trailing 5 years of weekly readings (0 = most net short, 100 = least net short / most net long). Null for the earliest readings. |

### Sample (live values, trimmed)

```json
{
  "series": "CFTC Leveraged Funds Positioning — E-mini S&P 500",
  "source": "CFTC Commitments of Traders, Traders in Financial Futures, futures only",
  "cadence": "Weekly; positions as of Tuesday close",
  "contract": {
    "name": "E-MINI S&P 500 STOCK INDEX - CHICAGO MERCANTILE EXCHANGE",
    "cftc_contract_market_code": "13874A"
  },
  "coverage": { "first_reading": "2006-06-13", "last_reading": "2026-11-17", "readings": 1067 },
  "readings": [
    { "date": "2006-06-13", "net_pct_oi": -8.02, "gross_pct_oi": 30.0, "net_contracts": -163791, "pctile_5y": null },
    "… 1,065 readings …",
    { "date": "2026-11-17", "net_pct_oi": -11.21, "gross_pct_oi": 30.07, "net_contracts": -234978, "pctile_5y": 83.5 }
  ]
}
```

## Use it

Ready-to-run examples live in this repository:

- **Python** (standard library only): [`examples/python/leverage.py`](examples/python/leverage.py)
- **JavaScript** (Node 18+, built-in `fetch`): [`examples/javascript/leverage.mjs`](examples/javascript/leverage.mjs)

Each fetches both feeds and prints the latest net and gross readings
with their as-of dates, then pulls the last ten S&P 500 readings from
the API's history route.

## Ways people use it

- **Positioning context.** A weekly, twenty-year read on how the
  leveraged-fund category is positioned in index futures — how big
  the structural short is, and whether it is being covered or added
  to — next to whatever the prime-brokerage prints say about cash
  books.
- **Deleveraging watches.** Gross exposure is where position
  reduction actually appears: net and gross falling together is a
  genuine de-grossing (the March 2020 shape); net covering while
  gross holds is hedging and short-covering (the November 2026
  shape).
- **Research and writing.** Every reading is dated to its Tuesday
  and traceable to a public CFTC report, so a figure quoted from
  the feed can be checked against the source in one step.

## FAQ

- **How often does it update?** Weekly. Positions are counted at
  Tuesday's close and published by the CFTC the following Friday at
  3:30 PM ET; the feeds are rebuilt after the release.
- **Where does the data come from?** The CFTC Commitments of
  Traders, Traders in Financial Futures report — the public census
  of U.S. futures positions.
- **Why are leveraged funds almost always net short?** Index
  futures are the market's standard hedge: the short future usually
  offsets a long book in cash equities, options or baskets that
  this census does not net against it. The net-short level is the
  structural state; the percentile against the series' own history
  is the reading.
- **Is this the leverage Goldman Sachs or Morgan Stanley report?**
  No. Their figures describe cash equity books at prime brokers, as
  a percent of fund equity, often beta-adjusted. This feed
  describes futures positions as a percent of open interest. The
  levels are never comparable; the direction over time can be.
- **What does it cost?** Nothing. No key, no signup.
- **Is this financial advice?** No. The feed republishes public
  positioning data for information. See Terms.

## Terms

The feeds are free to read and display with a visible credit —
"Leveraged Funds Positioning by Trifecta Signals" — linking back to
https://trifectasignals.com/leverage. The underlying data is the
work of the U.S. Commodity Futures Trading Commission and is
provided as published, as-is, without warranty; it is not financial
advice. The Trifecta Signals name and logo are not licensed by this
repository.

The example code in this repository is licensed under the MIT
License — see [LICENSE](LICENSE). The MIT License covers the code
only, not the feed data.

## More from Trifecta Signals

More free market tools, trackers, and research from Trifecta
Signals are collected on the [Resources page](https://trifectasignals.com/resources),
and every Trifecta feed is documented on the
[API page](https://trifectasignals.com/api). See also the companion
feeds, the
[Trifecta Fear Gauge](https://github.com/trifectasignals/fear-gauge-feed),
the
[Trifecta Oscillator](https://github.com/trifectasignals/oscillator-feed)
and the
[Trifecta Consumer Health Statistics](https://github.com/trifectasignals/consumer-health-data-feed).
