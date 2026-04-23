"""Technical analysis + pattern detection engine."""
import pandas as pd
import numpy as np
from scipy.signal import argrelextrema, find_peaks
from typing import Optional

from .fetcher import get_prices, get_current_price, get_institution_trades, get_name
from .models import (
    TaiwanPrice, TechnicalIndicators, AnalystSignal,
    InstitutionTrade, StockAnalysis,
)


def _prices_to_df(prices: list[TaiwanPrice]) -> pd.DataFrame:
    """Convert list of TaiwanPrice to sorted DataFrame indexed by date."""
    if not prices:
        return pd.DataFrame()
    data = [{"time": p.time, "open": p.open, "close": p.close,
             "high": p.high, "low": p.low, "volume": p.volume} for p in prices]
    df = pd.DataFrame(data)
    df["time"] = pd.to_datetime(df["time"])
    df.set_index("time", inplace=True)
    return df.sort_index()


def calculate_indicators(ticker: str, start_date: str, end_date: str) -> Optional[TechnicalIndicators]:
    """Calculate all technical indicators (RSI, KD, MACD, SMAs)."""
    prices = get_prices(ticker, start_date, end_date)
    if len(prices) < 60:
        return None

    df = _prices_to_df(prices)
    close = df["close"]
    high = df["high"]
    low = df["low"]

    # RSI(14)
    delta = close.diff()
    gain = delta.where(delta > 0, 0).rolling(14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(14).mean()
    rs = gain / loss
    rsi = 100 - (100 / (1 + rs))

    # KD (14-day)
    low14 = low.rolling(14).min()
    high14 = high.rolling(14).max()
    k_raw = 100 * (close - low14) / (high14 - low14)
    k_value = k_raw.rolling(3).mean()
    d_value = k_value.rolling(3).mean()

    # MACD (12, 26, 9)
    ema12 = close.ewm(span=12).mean()
    ema26 = close.ewm(span=26).mean()
    macd_line = ema12 - ema26
    macd_signal = macd_line.ewm(span=9).mean()
    macd_hist = macd_line - macd_signal

    # SMAs
    sma20 = close.rolling(20).mean()
    sma60 = close.rolling(60).mean()
    sma240 = close.rolling(240).mean()

    n = len(close)
    return TechnicalIndicators(
        rsi_14=float(rsi.iloc[-1]),
        k_value=float(k_value.iloc[-1]),
        d_value=float(d_value.iloc[-1]),
        macd=float(macd_line.iloc[-1]),
        macd_signal=float(macd_signal.iloc[-1]),
        macd_histogram=float(macd_hist.iloc[-1]),
        sma_20=float(sma20.iloc[-1]) if not sma20.isna().iloc[-1] else None,
        sma_60=float(sma60.iloc[-1]) if not sma60.isna().iloc[-1] else None,
        sma_240=float(sma240.iloc[-1]) if not sma240.isna().iloc[-1] else None,
        current_price=float(close.iloc[-1]),
        price_change_5d=float((close.iloc[-1] - close.iloc[-6]) / close.iloc[-6] * 100) if n >= 6 else 0.0,
        price_change_20d=float((close.iloc[-1] - close.iloc[-21]) / close.iloc[-21] * 100) if n >= 21 else 0.0,
    )


def analyze_technical(ticker: str, start_date: str, end_date: str) -> AnalystSignal:
    """Analyze using technical indicators — scoring model from reference."""
    indicators = calculate_indicators(ticker, start_date, end_date)

    if not indicators:
        return AnalystSignal(signal="neutral", confidence=0.0, reasoning="資料不足")

    rsi = indicators.rsi_14
    macd = indicators.macd_histogram
    sma20 = indicators.sma_20
    sma60 = indicators.sma_60
    current_price = indicators.current_price
    change_5d = indicators.price_change_5d

    score = 0
    reasons = []

    # RSI
    if rsi > 80:
        score -= 2
        reasons.append(f"RSI過高:{rsi:.1f}")
    elif rsi > 70:
        score -= 1
        reasons.append(f"RSI偏高:{rsi:.1f}")
    elif rsi < 20:
        score += 2
        reasons.append(f"RSI過低:{rsi:.1f}")
    elif rsi < 30:
        score += 1
        reasons.append(f"RSI偏低:{rsi:.1f}")

    # MACD histogram
    if macd > 1:
        score += 2
        reasons.append(f"MACD柱正:{macd:.2f}")
    elif macd < -1:
        score -= 2
        reasons.append(f"MACD柱負:{macd:.2f}")
    elif macd > 0:
        score += 1
        reasons.append(f"MACD正向:{macd:.2f}")
    else:
        score -= 1
        reasons.append(f"MACD負向:{macd:.2f}")

    # Price vs SMA20
    if sma20:
        if current_price > sma20 * 1.05:
            score += 2
            reasons.append(f"價格>SMA20:+{((current_price/sma20)-1)*100:.1f}%")
        elif current_price < sma20 * 0.95:
            score -= 2
            reasons.append(f"價格<SMA20:{((current_price/sma20)-1)*100:.1f}%")
        else:
            score += 1
            reasons.append("價格接近SMA20")

    # Price vs SMA60
    if sma60:
        if current_price > sma60:
            score += 1
            reasons.append("多頭排列")
        else:
            score -= 1
            reasons.append("空頭排列")

    # Short-term momentum
    if change_5d > 5:
        score -= 1
        reasons.append(f"5日漲幅過大:+{change_5d:.1f}%")
    elif change_5d < -5:
        score += 1
        reasons.append(f"5日跌幅較大:{change_5d:.1f}%")

    # Signal determination
    if score >= 4:
        signal = "bullish"
        confidence = min(60 + score * 8, 95.0)
    elif score <= -4:
        signal = "bearish"
        confidence = min(60 + abs(score) * 8, 95.0)
    elif score > 0:
        signal = "bullish"
        confidence = 55 + score * 5
    elif score < 0:
        signal = "bearish"
        confidence = 55 + abs(score) * 5
    else:
        signal = "neutral"
        confidence = 50

    indicator_str = f"RSI={rsi:.1f},MACD={macd:.2f},SMA20={sma20},SMA60={sma60}"
    return AnalystSignal(
        signal=signal,
        confidence=round(confidence, 1),
        reasoning=f"技術評分:{score}。{' '.join(reasons)} [{indicator_str}]"
    )


def analyze_institution(ticker: str, date: str) -> AnalystSignal:
    """Analyze institution flow — foreign/dealer/trust net buying."""
    trade = get_institution_trades(ticker, date)

    score = 0
    reasons = []

    if trade.foreign_net > 1000:
        score += 2
        reasons.append(f"外資買超:{trade.foreign_net:.1f}張")
    elif trade.foreign_net < -1000:
        score -= 2
        reasons.append(f"外資賣超:{trade.foreign_net:.1f}張")
    elif trade.foreign_net > 0:
        score += 1
        reasons.append(f"外資小買:{trade.foreign_net:.1f}張")

    if trade.total_net > 3000:
        score += 2
        reasons.append(f"三大法人淨買超:{trade.total_net:.1f}張")
    elif trade.total_net < -3000:
        score -= 2
        reasons.append(f"三大法人淨賣超:{trade.total_net:.1f}張")

    if score >= 3:
        signal = "bullish"
        confidence = min(60 + score * 8, 90.0)
    elif score <= -3:
        signal = "bearish"
        confidence = min(60 + abs(score) * 8, 90.0)
    elif score > 0:
        signal = "bullish"
        confidence = 55 + score * 5
    elif score < 0:
        signal = "bearish"
        confidence = 55 + abs(score) * 5
    else:
        signal = "neutral"
        confidence = 50

    return AnalystSignal(
        signal=signal,
        confidence=round(confidence, 1),
        reasoning=f"法人評分:{score}。{' '.join(reasons)}"
    )


def _linear_slope(y: np.ndarray) -> float:
    """Simple OLS slope of y vs index."""
    if len(y) < 2:
        return 0.0
    x = np.arange(len(y), dtype=float)
    x_mean = x.mean()
    y_mean = y.mean()
    num = np.sum((x - x_mean) * (y - y_mean))
    den = np.sum((x - x_mean) ** 2)
    return float(num / den) if den != 0 else 0.0


def detect_patterns(prices: list[TaiwanPrice]) -> list[str]:
    """Detect chart patterns: W底, Head&Shoulders, Triangle."""
    if len(prices) < 60:
        return []

    df = _prices_to_df(prices)
    close = df["close"].values
    high = df["high"].values
    low = df["low"].values
    n = len(close)

    patterns: list[str] = []

    # ------------------------------------------------------------------
    # W底 (Double Bottom): two local minima at similar levels (within 5%),
    # separated by 10-60 bars, with a recovery peak between them.
    #
    # Algorithm: For each local minimum found by argrelextrema, scan forward
    # within [10, 60] bars to find the lowest point in that window. If that
    # lowest point is at a similar level to the first bottom (within 5%),
    # and the peak between them is sufficiently above both bottoms (>3%),
    # the W底 is confirmed.
    # ------------------------------------------------------------------
    window = 12
    tolerance = 0.05
    minima_idx = argrelextrema(close, np.less_equal, order=window)[0]

    w_found = False
    for first_idx in minima_idx:
        # Reject minima at the very start or end of the series (boundary artifacts)
        if first_idx < 3 or first_idx >= n - 3:
            continue
        # Require first bottom to be a genuine local minimum:
        # price at first_idx must be lower than surrounding 3 bars
        if not (close[first_idx] < close[first_idx - 1]
                and close[first_idx] < close[first_idx - 2]
                and close[first_idx] < close[first_idx + 1]
                and close[first_idx] < close[first_idx + 2]):
            continue
        # Scan forward to find second bottom candidate (lowest in range)
        for dist in range(10, 61):
            second_idx = first_idx + dist
            if second_idx >= n:
                break
            first_bottom = close[first_idx]
            second_bottom = close[second_idx]
            # Second bottom must be at similar level to first bottom
            bottom_diff = abs(first_bottom - second_bottom) / max(first_bottom, second_bottom)
            if bottom_diff > tolerance:
                continue
            # Require peak between the two bottoms
            between = close[first_idx:second_idx + 1]
            peak_rel_height = (max(between) - max(first_bottom, second_bottom)) / max(first_bottom, second_bottom)
            if peak_rel_height > 0.03:
                patterns.append("W底")
                w_found = True
                break
        if w_found:
            break

    # ------------------------------------------------------------------
    # 頭肩頂 (Head & Shoulders): three peaks, middle highest,
    # outer peaks similar height (within 5%), head > shoulders by >5%.
    # Use scipy.signal.find_peaks for reliable peak detection.
    # ------------------------------------------------------------------
    if not w_found:
        peaks, _ = find_peaks(close, distance=30, height=np.percentile(close, 70))
        if len(peaks) >= 3:
            # Check all reasonable triples
            for i in range(len(peaks) - 2):
                l_idx = peaks[i]
                h_idx = peaks[i + 1]
                r_idx = peaks[i + 2]
                span = r_idx - l_idx
                if not (30 <= span <= 150):
                    continue
                left_p = close[l_idx]
                head = close[h_idx]
                right_p = close[r_idx]
                if head <= left_p or head <= right_p:
                    continue
                outer_diff = abs(left_p - right_p) / max(left_p, right_p)
                head_above = min(
                    (head - left_p) / left_p,
                    (head - right_p) / right_p,
                )
                if outer_diff <= tolerance and head_above > 0.05:
                    patterns.append("頭肩頂")
                    break

    # ------------------------------------------------------------------
    # Triangles: use linear regression slope on last 60 bars of high/low.
    # Ascending: high slope ~0, low slope > threshold (lows rising).
    # Descending: low slope ~0, high slope < threshold (highs falling).
    # ------------------------------------------------------------------
    recent = min(60, n)
    recent_highs = high[-recent:]
    recent_lows = low[-recent:]

    high_slope = _linear_slope(recent_highs)
    low_slope = _linear_slope(recent_lows)

    slope_thresh = 0.05   # per-bar slope threshold
    max_abs_slope = 0.005  # near-zero slope threshold

    if abs(high_slope) < max_abs_slope and low_slope > slope_thresh:
        patterns.append("上升三角")
    elif abs(low_slope) < max_abs_slope and high_slope < -slope_thresh:
        patterns.append("下降三角")

    return patterns


def generate_ai_summary(
    ticker: str,
    tech_signal: AnalystSignal,
    inst_signal: AnalystSignal,
    indicators: TechnicalIndicators,
    patterns: list[str],
) -> str:
    """Generate one-line AI summary combining multi-dimensional consensus."""
    signals = [tech_signal.signal, inst_signal.signal]
    bullish_count = signals.count("bullish")
    bearish_count = signals.count("bearish")

    if bullish_count >= 2:
        trend = "偏多"
    elif bearish_count >= 2:
        trend = "偏空"
    elif bullish_count == 1:
        trend = "中立偏多"
    elif bearish_count == 1:
        trend = "中立偏空"
    else:
        trend = "中立"

    rsi_val = indicators.rsi_14
    rsi_desc = "超買" if rsi_val > 70 else "超賣" if rsi_val < 30 else "正常"

    pattern_str = "".join(patterns) if patterns else ""

    return f"{get_name(ticker)}｜{trend}｜RSI:{rsi_val:.0f}({rsi_desc})｜{pattern_str}｜技術信心:{tech_signal.confidence:.0f}%｜法人信心:{inst_signal.confidence:.0f}%"


def analyze_stock(ticker: str, start_date: str, end_date: str) -> Optional[StockAnalysis]:
    """Full multi-dimensional analysis for a single stock."""
    prices = get_prices(ticker, start_date, end_date)
    if not prices:
        return None

    indicators = calculate_indicators(ticker, start_date, end_date)
    if not indicators:
        return None

    tech_signal = analyze_technical(ticker, start_date, end_date)
    inst_signal = analyze_institution(ticker, end_date)
    patterns = detect_patterns(prices)

    # Generate tags
    tags = []
    if tech_signal.signal == "bullish":
        tags.append("技術面偏多")
    elif tech_signal.signal == "bearish":
        tags.append("技術面偏空")

    if inst_signal.signal == "bullish":
        tags.append("法人偏多")
    elif inst_signal.signal == "bearish":
        tags.append("法人偏空")

    trade = get_institution_trades(ticker, end_date)
    if trade.foreign_net > 500:
        tags.append("外資大買")
    elif trade.foreign_net < -500:
        tags.append("外資大賣")

    if indicators.rsi_14 > 70:
        tags.append("RSI超買")
    elif indicators.rsi_14 < 30:
        tags.append("RSI超賣")

    if patterns:
        tags.extend(patterns)

    # KD golden/death cross
    k = indicators.k_value
    d = indicators.d_value
    if k > d and k < 30:
        tags.append("KD低檔黃金交叉")
    elif k < d and k > 70:
        tags.append("KD高檔死亡交叉")

    ai_summary = generate_ai_summary(ticker, tech_signal, inst_signal, indicators, patterns)

    # Price change 1d
    current_price = indicators.current_price
    prev_price = prices[-2].close if len(prices) >= 2 else current_price
    change_1d = (current_price - prev_price) / prev_price * 100

    return StockAnalysis(
        ticker=ticker,
        name=get_name(ticker),
        current_price=current_price,
        change_1d=round(change_1d, 2),
        technical_signal=tech_signal,
        institution_signal=inst_signal,
        indicators=indicators,
        patterns=patterns,
        tags=tags,
        ai_summary=ai_summary,
    )
