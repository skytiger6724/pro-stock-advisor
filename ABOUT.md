# About

**Pro Stock Advisor** is a quantitative stock analysis terminal for the Taiwan market (TWSE/TPEx), combining technical analysis, chart pattern recognition, and institutional flow monitoring with an Apple-inspired Light UI.

## What it does

- Fetches daily OHLCV data via `yfinance` for 19 major TWSE stocks
- Computes RSI, KD, MACD, and SMA indicators using pandas/numpy
- Detects chart patterns (W底, Head & Shoulders, Triangles) using `scipy.signal`
- Scores technical and institutional signals into a unified bullish/bearish/neutral verdict
- Renders an Apple Light dashboard with real-time search and animated stock cards

## Design Philosophy

> "The system won't break at 3am while the user is asleep."

Every component prioritizes correctness and maintainability over features:
- TDD-first: all core logic has failing tests before implementation
- P0 guardrails: no silent errors, no hardcoded secrets, blast-radius check on every change
- Single-step validation: change → verify → next

## Reference Sources

- Algorithm inspiration: [skytiger6724/taiwan-stock-advisor](https://github.com/skytiger6724/taiwan-stock-advisor)
- Design system: Apple Human Interface Guidelines (Light mode)

## Author

Built with Claude Code (Anthropic) + PUA dev loop methodology.
