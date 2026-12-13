"""Minimal client for Binance public market data.

Spot data comes from the public data mirror (data-api.binance.vision),
which needs no API key and is not geo-restricted. Futures endpoints are
optional and fail soft: callers get None instead of an exception when the
endpoint is unreachable from their region.
"""
import json
import time
import urllib.error
import urllib.request

SPOT_BASE = "https://data-api.binance.vision"
FUTURES_BASE = "https://fapi.binance.com"
USER_AGENT = "chainsight-market-snapshot/0.2 (+https://github.com/web3titan/chainsight-market-snapshot)"


class MarketDataError(RuntimeError):
    pass


def _get(base, path, timeout=20, retries=2):
    url = base + path
    last_err = None
    for attempt in range(retries + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return json.load(resp)
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as err:
            last_err = err
            if attempt < retries:
                time.sleep(0.5 * (attempt + 1))
    raise MarketDataError(f"GET {url} failed: {last_err}")


def ticker_24h(symbol):
    """24h rolling ticker for one spot symbol."""
    raw = _get(SPOT_BASE, f"/api/v3/ticker/24hr?symbol={symbol}")
    return {
        "last_price": float(raw["lastPrice"]),
        "change_pct_24h": float(raw["priceChangePercent"]),
        "high_24h": float(raw["highPrice"]),
        "low_24h": float(raw["lowPrice"]),
        "quote_volume_24h": float(raw["quoteVolume"]),
    }


def klines(symbol, interval="1d", limit=120):
    """OHLCV candles as parallel lists: opens, highs, lows, closes, volumes."""
    raw = _get(
        SPOT_BASE,
        f"/api/v3/klines?symbol={symbol}&interval={interval}&limit={limit}",
    )
    return {
        "open_time_ms": [int(k[0]) for k in raw],
        "opens": [float(k[1]) for k in raw],
        "highs": [float(k[2]) for k in raw],
        "lows": [float(k[3]) for k in raw],
        "closes": [float(k[4]) for k in raw],
        "volumes": [float(k[5]) for k in raw],
    }


def funding_rate(symbol):
    """Perpetual funding rate, or None when futures data is unavailable."""
    try:
        raw = _get(FUTURES_BASE, f"/fapi/v1/premiumIndex?symbol={symbol}", retries=0)
    except MarketDataError:
        return None
    if not isinstance(raw, dict) or "lastFundingRate" not in raw:
        return None
    return {
        "funding_rate": float(raw["lastFundingRate"]),
        "mark_price": float(raw["markPrice"]),
        "next_funding_time_ms": int(raw["nextFundingTime"]),
    }
