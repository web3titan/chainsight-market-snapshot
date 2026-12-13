#!/usr/bin/env python3
"""Market snapshot for the X dept morning/evening brief.
Fetches spot klines from Binance public data mirror, computes EMA/RSI/MACD,
recent swing high/low and classic pivot levels. Prints JSON.
Usage: python3 market_snapshot.py [BTCUSDT ETHUSDT BNBUSDT]
"""
import json, math, sys, urllib.request

BASE = "https://data-api.binance.vision"

def get(path):
    req = urllib.request.Request(BASE + path, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)

def ema(vals, n):
    k = 2 / (n + 1)
    out = [vals[0]]
    for v in vals[1:]:
        out.append(v * k + out[-1] * (1 - k))
    return out

def rsi(closes, n=14):
    gains, losses = [], []
    for i in range(1, len(closes)):
        d = closes[i] - closes[i - 1]
        gains.append(max(d, 0)); losses.append(max(-d, 0))
    ag = sum(gains[:n]) / n; al = sum(losses[:n]) / n
    for i in range(n, len(gains)):
        ag = (ag * (n - 1) + gains[i]) / n
        al = (al * (n - 1) + losses[i]) / n
    return 100.0 if al == 0 else 100 - 100 / (1 + ag / al)

def macd(closes):
    e12, e26 = ema(closes, 12), ema(closes, 26)
    line = [a - b for a, b in zip(e12, e26)]
    sig = ema(line, 9)
    return line[-1], sig[-1], line[-1] - sig[-1]

def analyze(symbol):
    out = {"symbol": symbol}
    t = get(f"/api/v3/ticker/24hr?symbol={symbol}")
    out["ticker24h"] = {k: float(t[k]) for k in ("lastPrice", "priceChangePercent", "highPrice", "lowPrice", "quoteVolume")}
    for interval, key in (("1d", "daily"), ("4h", "h4")):
        kl = get(f"/api/v3/klines?symbol={symbol}&interval={interval}&limit=120")
        closes = [float(k[4]) for k in kl]; highs = [float(k[2]) for k in kl]; lows = [float(k[3]) for k in kl]
        e20, e50 = ema(closes, 20), ema(closes, 50)
        m, s, h = macd(closes)
        last = kl[-1]
        out[key] = {
            "last_close": closes[-1],
            "candle_open_time_ms": last[0],
            "ema20": e20[-1], "ema50": e50[-1],
            "rsi14": rsi(closes),
            "macd": m, "macd_signal": s, "macd_hist": h,
            "high_14": max(highs[-14:]), "low_14": min(lows[-14:]),
            "high_30": max(highs[-30:]), "low_30": min(lows[-30:]),
            "vol_last": float(last[7]), "vol_avg20": sum(float(k[7]) for k in kl[-21:-1]) / 20,
        }
    # classic daily pivot from last completed daily candle
    kl = get(f"/api/v3/klines?symbol={symbol}&interval=1d&limit=3")
    prev = kl[-2]
    H, L, C = float(prev[2]), float(prev[3]), float(prev[4])
    P = (H + L + C) / 3
    out["pivot_prev_day"] = {"P": P, "R1": 2 * P - L, "S1": 2 * P - H, "R2": P + (H - L), "S2": P - (H - L)}
    return out

if __name__ == "__main__":
    syms = sys.argv[1:] or ["BTCUSDT", "ETHUSDT", "BNBUSDT"]
    print(json.dumps([analyze(s) for s in syms], indent=1))
