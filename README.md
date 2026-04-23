# Pro Stock Advisor

> Apple Light UI + Pro-grade quantitative analysis for Taiwan stocks (TWSE/TPEx).

## Features

- **Technical Analysis** — RSI(14), KD, MACD(12/26/9), SMA(20/60/240) scoring model
- **Chart Pattern Detection** — W底 (Double Bottom), 頭肩頂 (Head & Shoulders), 上升/下降三角 (Triangles) via `scipy.signal`
- **Institution Flow** — Foreign/trust/dealer net buying signals
- **AI Summary** — One-line multi-dimensional consensus per stock
- **Apple Light UI** — Vanilla JS + CSS, glassmorphism login, card grid, staggered animations

## Architecture

```
backend/
  data_engine/
    fetcher.py       — yfinance adapter (TWSE ticker mapping, MultiIndex column handling)
    analyzer.py      — TA engine + pattern detection + institution scoring
    models.py        — dataclasses (TaiwanPrice, TechnicalIndicators, StockAnalysis…)
  api/
    main.py          — FastAPI (login, snapshot, stock detail endpoints)
    auth.py          — Mock token auth (24h expiry)

frontend/
  index.html         — SPA entry
  src/
    main.js          — Hash-based router (#login / #dashboard)
    theme/apple.css  — Apple Light design system
    views/
      LoginView.js   — Glassmorphism login form
      Dashboard.js   — Stock grid + search filter + logout
    components/
      AppleCard.js   — Hover-scale card
      StockTag.js    — Signal tag

tests/
  test_analyzer.py   — 6 tests (KD, RSI, MACD, signal scoring)
  test_patterns.py   — 6 tests (W底, H&S, triangles, flat market)
  test_api.py        — 5 tests (login, auth, snapshot)
```

## Quick Start

```bash
# Backend
cd backend
pip install -r requirements.txt
uvicorn api.main:app --port 8000

# Frontend (separate terminal)
cd frontend
npx serve . -p 3000
```

Open http://localhost:3000 — **Demo login:** `admin` / `pro2026`

## Generate Live Snapshot

```bash
python backend/generate_snapshot.py
```

## API Endpoints

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/api/login` | — | Returns Bearer token |
| GET | `/api/market/snapshot` | Bearer | All 19 stocks with analysis |
| GET | `/api/stock/{ticker}` | Bearer | Full analysis for one stock |
| GET | `/api/health` | — | Health check |

## Tech Stack

Python 3.12+ · FastAPI · yfinance · pandas · scipy · numpy
Vanilla JS · ES Modules · CSS Custom Properties

## License

MIT
