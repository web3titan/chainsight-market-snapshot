# chainsight-market-snapshot

A zero-dependency Python CLI that prints a compact technical snapshot for
crypto spot pairs: 24h ticker, EMA20/EMA50, RSI(14), MACD, recent swing
high/low, and classic pivot support/resistance levels, for both daily and
4-hour timeframes. Output is JSON, designed to be piped into other tools,
bots, or report generators.

Data comes from Binance's public market-data mirror
(`data-api.binance.vision`), so no API key is required.

## Usage

```bash
# Default: BTC, ETH, BNB
python3 market_snapshot.py

# Custom symbols
python3 market_snapshot.py BTCUSDT SOLUSDT DOGEUSDT
```

Example output (trimmed):

```json
[
  {
    "symbol": "BTCUSDT",
    "ticker24h": {
      "lastPrice": 47990.0,
      "priceChangePercent": 0.521,
      "highPrice": 48745.12,
      "lowPrice": 47405.13
    },
    "daily": {
      "ema20": 52604.41,
      "ema50": 61341.41,
      "rsi14": 33.18,
      "macd": -5107.6
    }
  }
]
```

## What it computes

- **EMA20 / EMA50** on daily and 4h closes
- **RSI(14)** with Wilder-style smoothing
- **MACD** (12, 26, 9): line, signal, histogram
- **Swing high/low** over the recent window
- **Classic pivot levels** (P, R1–R3, S1–S3) from the previous period

## Requirements

- Python 3.8+ (standard library only, nothing to install)
- Network access to `data-api.binance.vision`

## License

MIT — see [LICENSE](LICENSE).

---

中文说明：零依赖的加密货币行情快照命令行工具，输出 BTC/ETH/BNB 等交易对的
24 小时行情、EMA、RSI、MACD 与枢轴点支撑/压力位，JSON 格式，方便接进
自己的报表或机器人。数据来自币安公开行情镜像，无需 API Key。
