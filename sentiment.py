"""Market sentiment helpers (public, no API key required)."""
import json
import urllib.error
import urllib.request

FNG_URL = "https://api.alternative.me/fng/?limit={limit}"


def fear_greed(limit=1):
    """Crypto Fear & Greed Index from alternative.me.

    Returns a list of {value, classification, timestamp} newest first,
    or None when the endpoint is unreachable.
    """
    try:
        req = urllib.request.Request(
            FNG_URL.format(limit=limit),
            headers={"User-Agent": "chainsight-market-snapshot/0.2"},
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            payload = json.load(resp)
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError):
        return None
    rows = payload.get("data") or []
    return [
        {
            "value": int(row["value"]),
            "classification": row["value_classification"],
            "timestamp": int(row["timestamp"]),
        }
        for row in rows
    ]
