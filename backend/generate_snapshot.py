#!/usr/bin/env python3
"""Generate market_snapshot.json from live data."""
import json
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datetime import datetime, timedelta
from backend.data_engine.analyzer import analyze_stock
from backend.data_engine.fetcher import TWSE_NAMES

TICKERS = list(TWSE_NAMES.keys())
end = datetime.now().strftime("%Y-%m-%d")
start = (datetime.now() - timedelta(days=180)).strftime("%Y-%m-%d")

results = []
for ticker in TICKERS:
    try:
        analysis = analyze_stock(ticker, start, end)
        if analysis:
            results.append({
                "ticker": ticker,
                "name": TWSE_NAMES[ticker],
                "current_price": analysis.current_price,
                "change_1d": analysis.change_1d,
                "tags": analysis.tags,
                "ai_summary": analysis.ai_summary,
                "technical_signal": analysis.technical_signal.signal,
                "institution_signal": analysis.institution_signal.signal,
                "confidence": analysis.technical_signal.confidence,
                "patterns": analysis.patterns,
            })
    except Exception as e:
        print(f"  {ticker}: {e}", file=sys.stderr)

snapshot = {
    "generated_at": datetime.now().isoformat(),
    "stocks": results,
}

output_path = os.path.join(os.path.dirname(__file__), "..", "market_snapshot.json")
with open(output_path, "w", encoding="utf-8") as f:
    json.dump(snapshot, f, ensure_ascii=False, indent=2)

print(f"Generated {output_path} with {len(results)} stocks")