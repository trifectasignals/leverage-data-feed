#!/usr/bin/env python3
"""Read the Trifecta Leveraged Funds Positioning feeds and print
the latest readings, then pull recent S&P 500 history from the API.

The feeds publish the CFTC's weekly leveraged funds positioning in
S&P 500 and Nasdaq-100 index futures — net and gross exposure as a
percent of open interest — with the full history back to June 2006.
They are free to read and display with attribution — see the
repository README for terms.

Feeds: https://trifectasignals.com/leverage-sp500.json
       https://trifectasignals.com/leverage-nasdaq100.json
API:   https://trifectasignals.com/api/leverage
Page:  https://trifectasignals.com/leverage

Standard library only. Run:  python3 leverage.py
"""

import http.client
import json
import urllib.request

FEEDS = {
    "S&P 500": "https://trifectasignals.com/leverage-sp500.json",
    "Nasdaq-100": "https://trifectasignals.com/leverage-nasdaq100.json",
}
HISTORY_URL = ("https://trifectasignals.com/api/leverage/history"
               "?contract=sp500&order=desc&limit=10")


def fetch_json(url: str, attempts: int = 3) -> dict:
    """Fetch and parse JSON, retrying truncated transfers."""
    last_error = None
    for _ in range(attempts):
        req = urllib.request.Request(
            url,
            headers={"User-Agent": "leverage-feed-example",
                     "Accept-Encoding": "identity"},
        )
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except (http.client.IncompleteRead, json.JSONDecodeError) as e:
            last_error = e
    raise RuntimeError(
        f"Could not read {url} after {attempts} attempts") from last_error


def main() -> None:
    for name, url in FEEDS.items():
        feed = fetch_json(url)
        last = feed["readings"][-1]
        print(f"{name} — {feed['coverage']['readings']} weekly "
              f"readings from {feed['coverage']['first_reading']}")
        print(f"  Latest ({last['date']}): net {last['net_pct_oi']:+.2f}% "
              f"of open interest, gross {last['gross_pct_oi']:.2f}%, "
              f"net contracts {last['net_contracts']:+,}, "
              f"trailing-5y percentile {last['pctile_5y']}")

    hist = fetch_json(HISTORY_URL)
    print(f"\nLast {hist['count']} S&P 500 readings (API, newest first):")
    for r in hist["readings"]:
        print(f"  {r['date']}: net {r['net_pct_oi']:+.2f}%, "
              f"gross {r['gross_pct_oi']:.2f}%")


if __name__ == "__main__":
    main()
