# Changelog

All notable changes to this project will be documented in this file.

## [1.0.0] — 2026-04-23

### Added
- **Data Engine** — yfinance adapter with TWSE ticker mapping and MultiIndex column handling for yfinance 1.3+
- **TA Core** — RSI(14), KD(14), MACD(12/26/9), SMA(20/60/240) with scoring model (bullish/bearish/neutral + confidence)
- **Pattern Detection** — W底 (Double Bottom), 頭肩頂 (Head & Shoulders), 上升三角, 下降三角 via `scipy.signal`
- **Institution Flow** — Foreign/trust/dealer net buying analysis (mock data)
- **AI Summary** — One-line multi-dimensional consensus per stock
- **FastAPI Backend** — `/api/login`, `/api/market/snapshot`, `/api/stock/{ticker}`, `/api/health`
- **Mock Auth** — 24h Bearer token with login/logout
- **Apple Light Frontend** — Vanilla JS SPA, glassmorphism login, stock card grid with search filter
- **CSS Animations** — fadeInUp stagger, hover scale, pulse tags, loading spinner, price flash
- **Snapshot Generator** — `generate_snapshot.py` producing `market_snapshot.json` for 19 stocks
- **17 Passing Tests** — analyzer (6), patterns (6), API (5)

### Fixed
- `TaiwanPrice.model_dump()` → field-access dict (dataclass, not Pydantic)
- CORS: `allow_origins=["*"] + credentials=True` → explicit localhost origins
- `AppleCard` called as class constructor → called as function
- Authorization header preflight handled by explicit `allow_headers`
