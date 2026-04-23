"""Tests for pattern detection — TDD approach.

Tests cover: W底 (Double Bottom), 頭肩頂 (Head & Shoulders),
ascending/descending triangles, flat market, and return type.
"""
import pytest
import sys
import os
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from backend.data_engine.analyzer import detect_patterns
from backend.data_engine.models import TaiwanPrice


# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------

def make_prices(closes: list[float]) -> list[TaiwanPrice]:
    """Build TaiwanPrice list from close values (OHLC derived deterministically).

    Uses a unique date per bar (month/day from consecutive days) so that
    pandas sort_index() preserves the original chronological order.
    """
    prices = []
    for i, close_p in enumerate(closes):
        high = close_p * 1.01
        low = close_p * 0.99
        open_p = close_p * 0.995
        month = (i // 28) + 1
        day = (i % 28) + 1
        time = f"2025-{month:02d}-{day:02d}"
        prices.append(TaiwanPrice(
            open=open_p,
            close=close_p,
            high=high,
            low=low,
            volume=1000000,
            time=time,
        ))
    return prices


def make_prices_with_ohlc(opens: list[float], highs: list[float],
                          lows: list[float], closes: list[float]) -> list[TaiwanPrice]:
    """Build TaiwanPrice list with explicit OHLC values and unique dates."""
    prices = []
    for i in range(len(closes)):
        month = (i // 28) + 1
        day = (i % 28) + 1
        time = f"2025-{month:02d}-{day:02d}"
        prices.append(TaiwanPrice(
            open=opens[i], close=closes[i],
            high=highs[i], low=lows[i],
            volume=1000000,
            time=time,
        ))
    return prices


def linear_prices(start: float, slope: float, n: int) -> list[TaiwanPrice]:
    """Generate prices along a straight line with small noise."""
    prices = []
    np.random.seed(42)
    for i in range(n):
        close_p = start + slope * i + np.random.normal(0, 0.3)
        month = (i // 28) + 1
        day = (i % 28) + 1
        time = f"2025-{month:02d}-{day:02d}"
        prices.append(TaiwanPrice(
            open=close_p * 0.995,
            close=close_p,
            high=close_p * 1.01,
            low=close_p * 0.99,
            volume=1000000,
            time=time,
        ))
    return prices


# ---------------------------------------------------------------------------
# Test 1: W底 (Double Bottom)
# ---------------------------------------------------------------------------

def test_w_bottom_detection():
    """W底 pattern must be detected in a clear W-shaped price series.

    Shape: down → bottom1 → up → down → bottom2 (~same level) → up.
    Expected: "W底" in patterns list.
    """
    raw = (
        [100.0] * 10 +
        [95.0, 90.0, 85.0, 80.0, 75.0, 70.0, 75.0, 80.0, 85.0, 90.0] +
        [88.0, 85.0, 82.0, 78.0, 75.0, 72.0, 75.0, 78.0, 82.0, 85.0, 90.0, 95.0] +
        [100.0] * 200  # long flat tail — forces any false W pairs to fail tolerance
    )
    prices = make_prices(raw)

    patterns = detect_patterns(prices)

    assert isinstance(patterns, list), "patterns must be a list"
    assert "W底" in patterns, f"W底 not detected. Got: {patterns}"


# ---------------------------------------------------------------------------
# Test 2: Head & Shoulders (頭肩頂)
# ---------------------------------------------------------------------------

def test_head_shoulders_detection():
    """Head & Shoulders top pattern must be detected.

    Shape: left_shoulder (~105) → valley (~75) → head (135) →
           valley (~75) → right_shoulder (~105).
    All three peaks are distinct local maxima separated by >30 bars.
    Expected: "頭肩頂" in patterns list.
    """
    # Build deterministic H&S: distinct peaks, deep valleys, correct proportions
    raw = []
    # Left shoulder: indices 0-15 (90->105), valley 16-46 (105->75)
    raw += [round(90 + 15 * (i / 15), 2) for i in range(16)]   # idx 0-15:  90->105
    raw += [round(105 - 30 * (i / 30), 2) for i in range(31)]  # idx 16-46: 105->75
    # Head: indices 47-77 (75->135), then 78-108 (135->75)
    raw += [round(75 + 60 * (i / 30), 2) for i in range(31)]   # idx 47-77:  75->135
    raw += [round(135 - 60 * (i / 30), 2) for i in range(31)]  # idx 78-108: 135->75
    # Right shoulder: indices 109-139 (75->105), then 140-170 (105->75)
    raw += [round(75 + 30 * (i / 30), 2) for i in range(31)]  # idx 109-139: 75->105
    raw += [round(105 - 30 * (i / 30), 2) for i in range(31)]  # idx 140-170: 105->75
    # Final flat recovery
    raw += [100.0] * 20  # idx 171-190

    prices = make_prices(raw)

    patterns = detect_patterns(prices)

    assert isinstance(patterns, list), "patterns must be a list"
    assert "頭肩頂" in patterns, f"頭肩頂 not detected. Got: {patterns}"


# ---------------------------------------------------------------------------
# Test 3: Ascending Triangle (上升三角)
# ---------------------------------------------------------------------------

def test_ascending_triangle_detection():
    """Ascending triangle: flat highs, rising lows.

    Construct: highs ~100 ± tiny noise, lows trending 70 → 95.
    Expected: "上升三角" in patterns list.
    """
    np.random.seed(99)
    n = 80
    opens, highs_fixed, lows_rising, closes = [], [], [], []
    for i in range(n):
        h = 100.0 + np.random.normal(0, 0.3)
        l = 70.0 + (25.0 / n) * i + np.random.normal(0, 0.3)
        c = (h + l) / 2
        closes.append(c)
        highs_fixed.append(h)
        lows_rising.append(l)
        opens.append(c * 0.995)

    prices = make_prices_with_ohlc(opens, highs_fixed, lows_rising, closes)

    patterns = detect_patterns(prices)

    assert isinstance(patterns, list), "patterns must be a list"
    assert "上升三角" in patterns, f"上升三角 not detected. Got: {patterns}"


# ---------------------------------------------------------------------------
# Test 4: Descending Triangle (下降三角)
# ---------------------------------------------------------------------------

def test_descending_triangle_detection():
    """Descending triangle: flat lows, falling highs.

    Construct: lows ~80 ± tiny noise, highs trending 100 → 65.
    Expected: "下降三角" in patterns list.
    """
    np.random.seed(77)
    n = 80
    opens, highs_falling, lows_fixed, closes = [], [], [], []
    for i in range(n):
        h = 100.0 - (35.0 / n) * i + np.random.normal(0, 0.3)
        l = 80.0 + np.random.normal(0, 0.3)
        c = (h + l) / 2
        closes.append(c)
        highs_falling.append(h)
        lows_fixed.append(l)
        opens.append(c * 0.995)

    prices = make_prices_with_ohlc(opens, highs_falling, lows_fixed, closes)

    patterns = detect_patterns(prices)

    assert isinstance(patterns, list), "patterns must be a list"
    assert "下降三角" in patterns, f"下降三角 not detected. Got: {patterns}"


# ---------------------------------------------------------------------------
# Test 5: Flat market → no patterns
# ---------------------------------------------------------------------------

def test_no_pattern_on_flat():
    """Flat/random market should not trigger W底, 頭肩頂, or triangles.

    Construct: random walk with tiny drift (±0.2% per bar).
    Expected: patterns list may be empty or not contain strong patterns.
    """
    np.random.seed(123)
    closes = [100.0]
    for _ in range(79):
        next_p = closes[-1] * (1 + np.random.normal(0, 0.002))
        closes.append(next_p)

    prices = make_prices(closes)

    patterns = detect_patterns(prices)

    assert isinstance(patterns, list), "patterns must be a list"
    # Flat markets should not produce W底 or 頭肩頂
    assert "W底" not in patterns, "W底 should not fire on flat market"
    assert "頭肩頂" not in patterns, "頭肩頂 should not fire on flat market"


# ---------------------------------------------------------------------------
# Test 6: Return type — always a list
# ---------------------------------------------------------------------------

def test_pattern_list_type():
    """detect_patterns must always return a list, even on empty input."""
    # Empty list
    result = detect_patterns([])
    assert isinstance(result, list), f"Empty input must return list, got {type(result)}"
    assert result == [], f"Empty input must return empty list, got {result}"

    # Insufficient data (< 60 bars)
    short_prices = make_prices([100.0] * 30)
    result = detect_patterns(short_prices)
    assert isinstance(result, list), f"Short input must return list, got {type(result)}"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
