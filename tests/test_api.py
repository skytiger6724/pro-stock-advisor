"""Tests for FastAPI endpoints."""
import pytest
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from fastapi.testclient import TestClient
from backend.api.main import app

client = TestClient(app)

def test_login_success():
    """Valid credentials → token."""
    resp = client.post("/api/login", json={"username": "admin", "password": "pro2026"})
    assert resp.status_code == 200
    assert "token" in resp.json()

def test_login_failure():
    """Wrong password → 401."""
    resp = client.post("/api/login", json={"username": "admin", "password": "wrong"})
    assert resp.status_code == 401

def test_health():
    """Health endpoint works."""
    resp = client.get("/api/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"

def test_snapshot_unauthorized():
    """No auth → 401."""
    resp = client.get("/api/market/snapshot")
    assert resp.status_code == 401

def test_snapshot_authorized():
    """Valid token → 200."""
    # login first
    login_resp = client.post("/api/login", json={"username": "admin", "password": "pro2026"})
    token = login_resp.json()["token"]
    resp = client.get("/api/market/snapshot", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
