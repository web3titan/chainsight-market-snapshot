#!/usr/bin/env python3
"""chainsight-market-snapshot: technical snapshot CLI for crypto spot pairs.

Prints 24h ticker stats plus EMA / RSI / MACD / Bollinger / ATR, swing
levels and classic pivot support-resistance for one or more symbols and
timeframes. Output is JSON by default (pipe-friendly) or a compact table.

Examples:
    python3 market_snapshot.py
    python3 market_snapshot.py BTCUSDT SOLUSDT --intervals 1d 4h 1h
    python3 market_snapshot.py ETHUSDT --format table --sentiment
"""
import argparse
import json
import sys

import binance_client
import indicators
import sentiment

DEFAULT_SYMBOLS = ["BTCUSDT", "ETHUSDT", "BNBUSDT"]
DEFAULT_INTERVALS = ["1d", "4h"]


def timeframe_snapshot(symbol, interval):
    candles = binance_client.klines(symbol, interval=interval, limit=160)
    closes, highs, lows = candles["closes"], candles["highs"], candles["lows"]
    price = closes[-1]
    ema20 = indicators.ema(closes, 20)[-1]
    ema50 = indicators.ema(closes, 50)[-1]
    macd_line, macd_signal, macd_hist = indicators.macd(closes)
    bb_upper, bb_mid, bb_lower = indicators.bollinger(closes)
    swing_high, swing_low = indicators.swing_levels(highs, lows)
    # Pivot levels come from the last completed candle.
    pivots = indicators.pivot_levels(highs[-2], lows[-2], closes[-2])
    return {
        "interval": interval,
        "last_close": price,
        "trend": indicators.trend_label(price, ema20, ema50),
        "ema20": round(ema20, 4),
        "ema50": round(ema50, 4),
        "rsi14": round(indicators.rsi(closes), 2),
        "macd": {
            "line": round(macd_line, 4),
            "signal": round(macd_signal, 4),
            "histogram": round(macd_hist, 4),
        },
        "bollinger": {
            "upper": round(bb_upper, 4),
            "middle": round(bb_mid, 4),
            "lower": round(bb_lower, 4),
        },
        "atr14": round(indicators.atr(highs, lows, closes), 4),
        "swing_high": swing_high,
        "swing_low": swing_low,
        "pivots": {k: round(v, 4) for k, v in pivots.items()},
    }


def symbol_snapshot(symbol, intervals, with_funding=False):
    snap = {"symbol": symbol, "ticker24h": binance_client.ticker_24h(symbol)}
    snap["timeframes"] = [timeframe_snapshot(symbol, iv) for iv in intervals]
    if with_funding:
        snap["funding"] = binance_client.funding_rate(symbol)
    return snap


def print_table(snapshots):
    for snap in snapshots:
        t = snap["ticker24h"]
        print(
            f"\n{snap['symbol']}  {t['last_price']}  "
            f"({t['change_pct_24h']:+.2f}% 24h)"
        )
        for tf in snap["timeframes"]:
            p = tf["pivots"]
            print(
                f"  [{tf['interval']}] trend={tf['trend']} "
                f"EMA20={tf['ema20']} EMA50={tf['ema50']} "
                f"RSI={tf['rsi14']} ATR={tf['atr14']}"
            )
            print(
                f"       resistance {p['r1']} -> {p['r2']} -> {p['r3']}   "
                f"support {p['s1']} -> {p['s2']} -> {p['s3']}"
            )


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Technical snapshot for crypto spot pairs (JSON or table)."
    )
    parser.add_argument("symbols", nargs="*", default=DEFAULT_SYMBOLS,
                        help="spot symbols, e.g. BTCUSDT ETHUSDT")
    parser.add_argument("--intervals", nargs="+", default=DEFAULT_INTERVALS,
                        help="kline intervals, e.g. 1d 4h 1h")
    parser.add_argument("--format", choices=["json", "table"], default="json")
    parser.add_argument("--sentiment", action="store_true",
                        help="append the Fear & Greed Index")
    parser.add_argument("--funding", action="store_true",
                        help="append perpetual funding rate when available")
    args = parser.parse_args(argv)

    snapshots = []
    for symbol in args.symbols:
        try:
            snapshots.append(
                symbol_snapshot(symbol.upper(), args.intervals, args.funding)
            )
        except binance_client.MarketDataError as err:
            print(f"warning: {symbol}: {err}", file=sys.stderr)

    output = {"snapshots": snapshots}
    if args.sentiment:
        output["fear_greed"] = sentiment.fear_greed(limit=7)

    if args.format == "table":
        print_table(snapshots)
        if args.sentiment and output["fear_greed"]:
            latest = output["fear_greed"][0]
            print(
                f"\nFear & Greed: {latest['value']} "
                f"({latest['classification']})"
            )
    else:
        print(json.dumps(output, indent=2))
    return 0 if snapshots else 1


if __name__ == "__main__":
    sys.exit(main())
