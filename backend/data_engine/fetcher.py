"""yfinance adapter for Taiwan stocks — fetcher module."""
import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta
from typing import Optional

from .models import TaiwanPrice, InstitutionTrade


# Taiwan stock ticker mapping for yfinance
TWSE_TICKERS = {
    "2330": "2330.TW",
    "2317": "2317.TW",
    "2454": "2454.TW",
    "2303": "2303.TW",
    "2881": "2881.TW",
    "2891": "2891.TW",
    "2002": "2002.TW",
    "1101": "1101.TW",
    "1216": "1216.TW",
    "2912": "2912.TW",
    "2308": "2308.TW",
    "2327": "2327.TW",
    "3008": "3008.TW",
    "2412": "2412.TW",
    "4904": "4904.TW",
    "3045": "3045.TW",
    "5871": "5871.TW",
    "0050": "0050.TW",
    "0056": "0056.TW",
}

# Short names for display
TWSE_NAMES = {
    "2330": "台積電",
    "2317": "鴻海",
    "2454": "聯發科",
    "2303": "聯電",
    "2881": "兆豐金",
    "2891": "中信金",
    "2002": "中鋼",
    "1101": "台泥",
    "1216": "統一",
    "2912": "統一超",
    "2308": "台達電",
    "2327": "國巨",
    "3008": "大立光",
    "2412": "中華電",
    "4904": "遠傳",
    "3045": "龍頭",
    "5871": "中租-KY",
    "0050": "元大台灣50",
    "0056": "元大高股息",
}


def normalize_ticker(ticker: str) -> str:
    """Convert ticker to yfinance format."""
    if ".TW" in ticker:
        return ticker
    return TWSE_TICKERS.get(ticker, f"{ticker}.TW")


def get_name(ticker: str) -> str:
    """Get short name for ticker."""
    return TWSE_NAMES.get(ticker, ticker)


def _get_col(df: pd.DataFrame, col_name: str) -> pd.Series:
    """Get column from DataFrame as Series, handling MultiIndex columns from yfinance 1.3+."""
    if isinstance(df.columns, pd.MultiIndex):
        if col_name in df.columns.get_level_values(0):
            level_1_vals = [c[1] for c in df.columns if c[0] == col_name]
            if level_1_vals:
                return df[(col_name, level_1_vals[0])].squeeze()
        return pd.Series(dtype=float)
    return df[col_name].squeeze()


def get_prices(ticker: str, start_date: str, end_date: str) -> list[TaiwanPrice]:
    """Fetch historical price data for Taiwan stock."""
    yf_ticker = normalize_ticker(ticker)
    data = yf.download(yf_ticker, start=start_date, end=end_date, progress=False)

    if data.empty:
        return []

    open_col = _get_col(data, "Open")
    close_col = _get_col(data, "Close")
    high_col = _get_col(data, "High")
    low_col = _get_col(data, "Low")
    volume_col = _get_col(data, "Volume")

    prices = []
    for idx in data.index:
        prices.append(TaiwanPrice(
            open=float(open_col.loc[idx]),
            close=float(close_col.loc[idx]),
            high=float(high_col.loc[idx]),
            low=float(low_col.loc[idx]),
            volume=int(volume_col.loc[idx]),
            time=idx.strftime("%Y-%m-%d"),
        ))
    return prices


def get_current_price(ticker: str) -> float:
    """Get most recent closing price."""
    yf_ticker = normalize_ticker(ticker)
    stock = yf.Ticker(yf_ticker)
    hist = stock.history(period="5d")
    if hist.empty:
        raise ValueError(f"No price data for {ticker}")
    close_col = _get_col(hist, "Close")
    return float(close_col.iloc[-1])


def get_stock_info(ticker: str) -> dict:
    """Get stock info including market cap, PE, dividend yield."""
    yf_ticker = normalize_ticker(ticker)
    stock = yf.Ticker(yf_ticker)
    info = stock.info

    return {
        "market_cap": info.get("marketCap"),
        "pe_ratio": info.get("trailingPE"),
        "pb_ratio": info.get("priceToBook"),
        "dividend_yield": info.get("dividendYield"),
        "roe": info.get("returnOnEquity"),
        "debt_to_equity": info.get("debtToEquity"),
        "revenue": info.get("totalRevenue"),
        "net_income": info.get("netIncomeToCommon"),
        "eps": info.get("trailingEps"),
        "book_value": info.get("bookValue"),
        "fcf_per_share": info.get("freeCashflow"),
        "operating_margin": info.get("operatingMargin"),
        "net_margin": info.get("profitMargin"),
        "short_name": info.get("shortName"),
        "sector": info.get("sector"),
        "industry": info.get("industry"),
    }


# Institution data — mock for now (yfinance doesn't provide this)
MOCK_INSTITUTION_DATA = {
    "2330": {"date": "2026-04-18", "foreign_net": 12547.3, "trust_net": -2847.1, "dealer_net": -892.5, "total_net": 8807.7},
    "2317": {"date": "2026-04-18", "foreign_net": -1823.4, "trust_net": 456.2, "dealer_net": 234.1, "total_net": -1133.1},
    "2454": {"date": "2026-04-18", "foreign_net": 872.5, "trust_net": 123.4, "dealer_net": -45.2, "total_net": 950.7},
    "2881": {"date": "2026-04-18", "foreign_net": 542.1, "trust_net": 234.5, "dealer_net": -87.3, "total_net": 689.3},
    "2412": {"date": "2026-04-18", "foreign_net": 123.4, "trust_net": 56.7, "dealer_net": -12.3, "total_net": 167.8},
}


def get_institution_trades(ticker: str, date: str) -> InstitutionTrade:
    """Get three major investors trading data."""
    mock = MOCK_INSTITUTION_DATA.get(ticker, {
        "date": date, "foreign_net": 0, "trust_net": 0, "dealer_net": 0, "total_net": 0
    })
    return InstitutionTrade(
        ticker=ticker,
        date=mock["date"],
        foreign_net=mock["foreign_net"],
        trust_net=mock["trust_net"],
        dealer_net=mock["dealer_net"],
        total_net=mock["total_net"],
    )
