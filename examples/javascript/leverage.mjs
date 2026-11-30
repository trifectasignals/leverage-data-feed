// Read the Trifecta Leveraged Funds Positioning feeds and print
// the latest readings, then pull recent S&P 500 history from
// the API.
//
// The feeds publish the CFTC's weekly leveraged funds positioning
// in S&P 500 and Nasdaq-100 index futures — net and gross exposure
// as a percent of open interest — with the full history back to
// June 2006. They are free to read and display with attribution —
// see the repository README for terms.
//
// Feeds: https://trifectasignals.com/leverage-sp500.json
//        https://trifectasignals.com/leverage-nasdaq100.json
// API:   https://trifectasignals.com/api/leverage
// Page:  https://trifectasignals.com/leverage
//
// Run with Node 18+:  node leverage.mjs

const FEEDS = {
  "S&P 500": "https://trifectasignals.com/leverage-sp500.json",
  "Nasdaq-100": "https://trifectasignals.com/leverage-nasdaq100.json",
};
const HISTORY_URL =
  "https://trifectasignals.com/api/leverage/history" +
  "?contract=sp500&order=desc&limit=10";

async function fetchJson(url) {
  const res = await fetch(url);
  if (!res.ok) throw new Error(`Request failed: ${res.status} ${url}`);
  return res.json();
}

const fmt = (v, d = 2) =>
  (v < 0 ? "-" : "+") + Math.abs(v).toFixed(d) + "%";

for (const [name, url] of Object.entries(FEEDS)) {
  const feed = await fetchJson(url);
  const last = feed.readings[feed.readings.length - 1];
  console.log(
    `${name} — ${feed.coverage.readings} weekly readings from ` +
    `${feed.coverage.first_reading}`);
  console.log(
    `  Latest (${last.date}): net ${fmt(last.net_pct_oi)} of open ` +
    `interest, gross ${last.gross_pct_oi.toFixed(2)}%, net contracts ` +
    `${last.net_contracts.toLocaleString("en-US")}, trailing-5y ` +
    `percentile ${last.pctile_5y}`);
}

const hist = await fetchJson(HISTORY_URL);
console.log(`\nLast ${hist.count} S&P 500 readings (API, newest first):`);
for (const r of hist.readings) {
  console.log(`  ${r.date}: net ${fmt(r.net_pct_oi)}, gross ${r.gross_pct_oi.toFixed(2)}%`);
}
