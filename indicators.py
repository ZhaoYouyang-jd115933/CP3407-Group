from typing import List, Dict, Optional

def _sma(values: List[float], window: int) -> List[Optional[float]]:
    out: List[Optional[float]] = [None] * len(values)
    if window <= 0:
        return out
    s = 0.0
    for i, v in enumerate(values):
        s += v
        if i >= window:
            s -= values[i - window]
        if i >= window - 1:
            out[i] = s / window
    return out

def _ema(values: List[float], span: int) -> List[Optional[float]]:
    out: List[Optional[float]] = [None] * len(values)
    if span <= 0 or not values:
        return out
    alpha = 2.0 / (span + 1.0)
    ema = values[0]
    out[0] = ema
    for i in range(1, len(values)):
        ema = alpha * values[i] + (1 - alpha) * ema
        out[i] = ema
    return out

def _rsi(values: List[float], window: int = 14) -> List[Optional[float]]:
    out: List[Optional[float]] = [None] * len(values)
    if len(values) < window + 1:
        return out

    gains: List[float] = [0.0] * len(values)
    losses: List[float] = [0.0] * len(values)

    for i in range(1, len(values)):
        delta = values[i] - values[i - 1]
        gains[i] = max(delta, 0.0)
        losses[i] = max(-delta, 0.0)

    avg_gain = sum(gains[1 : window + 1]) / window
    avg_loss = sum(losses[1 : window + 1]) / window

    rs = (avg_gain / avg_loss) if avg_loss != 0 else float("inf")
    out[window] = 100.0 - (100.0 / (1.0 + rs))

    for i in range(window + 1, len(values)):
        avg_gain = (avg_gain * (window - 1) + gains[i]) / window
        avg_loss = (avg_loss * (window - 1) + losses[i]) / window
        rs = (avg_gain / avg_loss) if avg_loss != 0 else float("inf")
        out[i] = 100.0 - (100.0 / (1.0 + rs))

    return out

def _drawdown(values: List[float]) -> List[Optional[float]]:
    out: List[Optional[float]] = [None] * len(values)
    peak = None
    for i, v in enumerate(values):
        if peak is None or v > peak:
            peak = v
        if peak and peak != 0:
            out[i] = (v / peak) - 1.0
        else:
            out[i] = None
    return out

def compute_indicators(rows: List[Dict]) -> List[Dict]:
    closes = [float(r["Close"]) for r in rows if r.get("Close") is not None]
    # Defensive: if we filtered None earlier, this aligns
    sma5 = _sma(closes, 5)
    sma20 = _sma(closes, 20)
    rsi14 = _rsi(closes, 14)

    ema12 = _ema(closes, 12)
    ema26 = _ema(closes, 26)

    macd: List[Optional[float]] = [None] * len(closes)
    for i in range(len(closes)):
        if ema12[i] is not None and ema26[i] is not None:
            macd[i] = float(ema12[i] - ema26[i])

    # Signal line EMA on MACD (fill None with first non-None for stability)
    macd_vals: List[float] = []
    for v in macd:
        macd_vals.append(v if v is not None else 0.0)
    macd_signal = _ema(macd_vals, 9)

    dd = _drawdown(closes)

    out: List[Dict] = []
    for i, r in enumerate(rows):
        out.append({
            "Date": r["Date"],
            "sma_5": sma5[i],
            "sma_20": sma20[i],
            "rsi_14": rsi14[i],
            "macd": macd[i],
            "macd_signal": macd_signal[i],
            "drawdown": dd[i],
        })
    return out