"""Rule-based approximation of the Fractal Model.

Signal sequence implemented:
1. Daily bias from the previous daily candle (Candle 2 closure).
2. Higher-timeframe reversal: sweep of prior HTF extreme and close back
   through the prior HTF open in the bias direction.
3. CISD (change in state of delivery): close crosses the open of the
   last opposing candle.
4. Entry trigger: break of the protected swing (recent pivot high/low).
Educational project only - not financial advice.
"""
from dataclasses import dataclass

@dataclass
class Candle:
    time: str
    open: float
    high: float
    low: float
    close: float

def daily_bias(daily):
    """+1 bullish, -1 bearish, 0 neutral from last completed daily candle."""
    if len(daily) < 2:
        return 0
    prev = daily[-2]
    if prev.close > prev.open:
        return 1
    if prev.close < prev.open:
        return -1
    return 0

def htf_reversal(htf, bias):
    if len(htf) < 3 or bias == 0:
        return False
    prev, last = htf[-3], htf[-2]  # last completed HTF candles
    if bias == 1:
        return last.low < prev.low and last.close > prev.open
    return last.high > prev.high and last.close < prev.open

def cisd(candles, bias):
    if len(candles) < 3 or bias == 0:
        return False
    last = candles[-2]  # last completed candle
    for c in reversed(candles[:-2]):
        if bias == 1 and c.close < c.open:   # last bearish candle
            return last.close > c.open
        if bias == -1 and c.close > c.open:  # last bullish candle
            return last.close < c.open
    return False

def protected_swing(candles, bias, length=5):
    """Most recent pivot high (long stop reference is pivot low)."""
    window = candles[-(length * 2 + 2):-1]
    if len(window) < length:
        return None
    if bias == 1:
        return min(c.low for c in window)
    if bias == -1:
        return max(c.high for c in window)
    return None

def swing_break(candles, bias, length=5):
    if len(candles) < length + 3:
        return False
    last = candles[-2]
    prior = candles[-(length + 3):-2]
    if bias == 1:
        return last.close > max(c.high for c in prior)
    if bias == -1:
        return last.close < min(c.low for c in prior)
    return False

def fair_value_gap(candles, bias):
    if len(candles) < 4:
        return False
    a, b = candles[-4], candles[-2]
    if bias == 1:
        return b.low > a.high
    if bias == -1:
        return b.high < a.low
    return False

def evaluate(daily, htf, candles, cfg):
    """Return signal dict or None. cfg is the loaded config.json dict."""
    bias = daily_bias(daily)
    if bias == 0:
        return None
    checks = {
        "bias": True,
        "htf_reversal": htf_reversal(htf, bias),
        "cisd": cisd(candles, bias),
        "swing_break": swing_break(candles, bias, cfg["protected_swing_length"]),
        "fvg": fair_value_gap(candles, bias),
    }
    required = ["bias", "cisd", "swing_break"]
    if cfg.get("require_htf_reversal", True):
        required.append("htf_reversal")
    if cfg.get("require_fvg", False):
        required.append("fvg")
    if not all(checks[k] for k in required):
        return {"bias": bias, "checks": checks, "signal": None}
    entry = candles[-2].close
    stop = protected_swing(candles, bias, cfg["protected_swing_length"])
    if stop is None or (bias == 1 and stop >= entry) or (bias == -1 and stop <= entry):
        return {"bias": bias, "checks": checks, "signal": None}
    risk = abs(entry - stop)
    target = entry + bias * risk * cfg["reward_risk_ratio"]
    return {"bias": bias, "checks": checks,
            "signal": {"direction": "BUY" if bias == 1 else "SELL",
                       "entry": entry, "stop_loss": stop, "take_profit": target}}
