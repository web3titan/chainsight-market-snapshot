# Changelog

## 0.2.0 — 2026-12-14

- Split the single script into modules: `indicators.py`,
  `binance_client.py`, `sentiment.py`, and a thin CLI.
- New indicators: Bollinger Bands, ATR, trend label.
- CLI flags: `--intervals`, `--format json|table`, `--sentiment`,
  `--funding`.
- Fear & Greed Index support via alternative.me.
- Perpetual funding rate support with graceful fallback.
- Offline unit tests for all indicator functions.
- Pivot levels now explicitly use the last completed candle.

## 0.1.0 — 2026-12-14

- Initial release: 24h ticker, EMA20/50, RSI, MACD, swing levels and
  classic pivots for BTC/ETH/BNB on daily and 4h timeframes, JSON output.
