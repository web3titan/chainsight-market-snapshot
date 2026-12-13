# chainsight-market-snapshot

A zero-dependency Python CLI that prints a compact technical snapshot for
crypto spot pairs: 24h ticker stats, EMA20/EMA50 trend read, RSI(14),
MACD, Bollinger Bands, ATR, recent swing levels, and classic pivot
support/resistance — per symbol, per timeframe, as JSON or a readable
table. Built to be piped into report generators, bots, and dashboards.

Spot data comes from Binance's public market-data mirror
(`data-api.binance.vision`), so **no API key is required**. The optional
Fear & Greed Index comes from alternative.me. Perpetual funding rates are
supported where the futures endpoint is reachable and degrade gracefully
to `null` where it is not.

This tool powers the twice-daily BTC/ETH/BNB market briefs published by
the ChainSight research desk; the indicator and pivot-level logic here is
the same code used to produce those reports.

## Quick start

```bash
git clone https://github.com/web3titan/chainsight-market-snapshot.git
cd chainsight-market-snapshot

# Default: BTC, ETH, BNB on daily + 4h, JSON output
python3 market_snapshot.py

# Human-readable table with sentiment
python3 market_snapshot.py BTCUSDT --format table --sentiment

# Custom symbols and timeframes
python3 market_snapshot.py SOLUSDT DOGEUSDT --intervals 1d 4h 1h

# Include perpetual funding rate (where available)
python3 market_snapshot.py BTCUSDT --funding
```

Example table output:

```
BTCUSDT  48097.05  (+0.91% 24h)
  [1d] trend=downtrend EMA20=52616.08 EMA50=61354.64 RSI=33.53 ATR=3298.72
       resistance 48294.98 -> 48964.57 -> 49641.16   support 46948.80 -> 46272.21 -> 45602.62
  [4h] trend=mixed EMA20=47758.69 EMA50=48626.71 RSI=52.59 ATR=922.25
       resistance 48131.44 -> 48401.74 -> 48713.47   support 47549.41 -> 47237.68 -> 46967.38

Fear & Greed: 7 (Extreme Fear)
```

## What it computes

| Module | Contents |
| --- | --- |
| `indicators.py` | SMA, EMA, RSI (Wilder), MACD, Bollinger Bands, ATR, classic pivots, swing levels, trend label — pure functions, unit-tested |
| `binance_client.py` | Public spot ticker/klines with retries; optional futures funding rate |
| `sentiment.py` | Crypto Fear & Greed Index (alternative.me) |
| `market_snapshot.py` | CLI: argument parsing, snapshot assembly, JSON/table output |

Pivot levels are calculated from the last completed candle of each
timeframe, which is how the levels are quoted in the daily briefs.

## Requirements

- Python 3.8+ — standard library only, nothing to install
- Network access to `data-api.binance.vision` (and `api.alternative.me`
  for `--sentiment`)

## Tests

```bash
python3 -m unittest test_indicators -v
```

Tests run fully offline against synthetic series.

## Roadmap

- [ ] Weekly timeframe presets for weekend briefs
- [ ] CSV export for spreadsheet workflows
- [ ] Optional webhook posting (Telegram / Discord)
- [ ] More sentiment sources (long/short ratio, liquidation feed)

## License

MIT — see [LICENSE](LICENSE).

---

中文说明：零依赖的加密货币行情快照命令行工具。输入交易对（默认
BTC/ETH/BNB），输出 24 小时行情、EMA 趋势、RSI、MACD、布林带、ATR
与枢轴点支撑/压力位，日线与 4 小时线各一份，JSON 或表格两种格式。
数据来自币安公开行情镜像，无需 API Key；可选附带恐惧贪婪指数与
永续合约资金费率。本工具是链见 ChainSight 早晚报的点位计算引擎。
