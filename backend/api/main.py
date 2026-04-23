"""FastAPI entry point."""
from fastapi import FastAPI, HTTPException, Header
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional
import json
import os

from .auth import login, verify_token
from backend.data_engine.analyzer import analyze_stock
from backend.data_engine.fetcher import TWSE_NAMES

app = FastAPI(title="Pro Stock Advisor API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_current_user(authorization: Optional[str] = Header(None)) -> str:
    """Extract + verify user from Bearer token."""
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Unauthorized")
    token = authorization[7:]
    user = verify_token(token)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    return user


@app.post("/api/login")
def api_login(data: dict):
    """Mock login endpoint."""
    username = data.get("username", "")
    password = data.get("password", "")
    result = login(username, password)
    if not result:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    return result


@app.get("/api/market/snapshot")
def api_market_snapshot(authorization: Optional[str] = Header(None)):
    """Return market snapshot JSON."""
    get_current_user(authorization)

    # Try to load from file
    snapshot_path = os.path.join(os.path.dirname(__file__), "..", "..", "market_snapshot.json")
    if os.path.exists(snapshot_path):
        with open(snapshot_path) as f:
            return json.load(f)

    # Fallback: return basic stock list
    return {
        "stocks": [
            {"ticker": t, "name": TWSE_NAMES.get(t, t)}
            for t in TWSE_NAMES
        ],
        "generated_at": None,
    }


@app.get("/api/stock/{ticker}")
def api_stock(ticker: str, start: str, end: str, authorization: Optional[str] = Header(None)):
    """Full analysis for a single stock."""
    get_current_user(authorization)
    result = analyze_stock(ticker, start, end)
    if not result:
        raise HTTPException(status_code=404, detail="No data for ticker")
    return result


@app.get("/api/health")
def api_health():
    """Health check."""
    return {"status": "ok"}
