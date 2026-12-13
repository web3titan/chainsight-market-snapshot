"""Technical indicators computed from OHLCV series.

Pure functions, standard library only. Every function takes plain lists of
floats and returns floats or lists of floats, so they are easy to unit test
and reuse outside this project.
"""
import math


def sma(values, period):
    """Simple moving average series; first value aligns at index period-1."""
    if len(values) < period:
        raise ValueError("not enough data for SMA period")
    out = []
    window = sum(values[:period])
    out.append(window / period)
    for i in range(period, len(values)):
        window += values[i] - values[i - period]
        out.append(window / period)
    return out


def ema(values, period):
    """Exponential moving average series, seeded with the first value."""
    if not values:
        raise ValueError("empty series")
    k = 2.0 / (period + 1)
    out = [values[0]]
    for v in values[1:]:
        out.append(v * k + out[-1] * (1 - k))
    return out


def rsi(closes, period=14):
    """Relative Strength Index with Wilder smoothing. Returns 0-100."""
    if len(closes) <= period:
        raise ValueError("not enough data for RSI")
    gains, losses = [], []
    for i in range(1, len(closes)):
        d = closes[i] - closes[i - 1]
        gains.append(max(d, 0.0))
        losses.append(max(-d, 0.0))
    avg_gain = sum(gains[:period]) / period
    avg_loss = sum(losses[:period]) / period
    for i in range(period, len(gains)):
        avg_gain = (avg_gain * (period - 1) + gains[i]) / period
        avg_loss = (avg_loss * (period - 1) + losses[i]) / period
    if avg_loss == 0:
        return 100.0
    return 100.0 - 100.0 / (1.0 + avg_gain / avg_loss)


def macd(closes, fast=12, slow=26, signal=9):
    """MACD line, signal line and histogram (latest values)."""
    fast_ema = ema(closes, fast)
    slow_ema = ema(closes, slow)
    line = [a - b for a, b in zip(fast_ema, slow_ema)]
    sig = ema(line, signal)
    return line[-1], sig[-1], line[-1] - sig[-1]


def bollinger(closes, period=20, mult=2.0):
    """Bollinger Bands: (upper, middle, lower) at the latest close."""
    if len(closes) < period:
        raise ValueError("not enough data for Bollinger Bands")
    window = closes[-period:]
    mid = sum(window) / period
    var = sum((x - mid) ** 2 for x in window) / period
    sd = math.sqrt(var)
    return mid + mult * sd, mid, mid - mult * sd


def atr(highs, lows, closes, period=14):
    """Average True Range with Wilder smoothing."""
    if len(closes) <= period:
        raise ValueError("not enough data for ATR")
    trs = []
    for i in range(1, len(closes)):
        tr = max(
            highs[i] - lows[i],
            abs(highs[i] - closes[i - 1]),
            abs(lows[i] - closes[i - 1]),
        )
        trs.append(tr)
    value = sum(trs[:period]) / period
    for tr in trs[period:]:
        value = (value * (period - 1) + tr) / period
    return value


def pivot_levels(high, low, close):
    """Classic floor-trader pivot points from one period's H/L/C."""
    p = (high + low + close) / 3.0
    rng = high - low
    return {
        "pivot": p,
        "r1": 2 * p - low,
        "r2": p + rng,
        "r3": high + 2 * (p - low),
        "s1": 2 * p - high,
        "s2": p - rng,
        "s3": low - 2 * (high - p),
    }


def swing_levels(highs, lows, window=20):
    """Highest high / lowest low over the trailing window (excl. last bar)."""
    h = highs[-window - 1:-1] or highs[:-1]
    l = lows[-window - 1:-1] or lows[:-1]
    return max(h), min(l)


def trend_label(price, ema_fast, ema_slow):
    """Coarse trend read from price vs EMA stack."""
    if price > ema_fast > ema_slow:
        return "uptrend"
    if price < ema_fast < ema_slow:
        return "downtrend"
    return "mixed"
