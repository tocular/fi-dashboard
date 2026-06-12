"""
Live Fixed Income Markets Dashboard (Streamlit)
================================================

A single-screen read on rates, the curve, credit, volatility, funding, and
cross-asset context for a fixed income generalist.

Data strategy — hybrid, free sources:
  * FRED (via `fredapi`) is the backbone for END-OF-DAY series: treasury
    yields, credit OAS spreads, breakevens, real yields, funding rates.
  * Yahoo Finance (via `yfinance`) covers what FRED lacks or what benefits
    from INTRADAY freshness: the MOVE index, VIX, the dollar and oil futures,
    and credit-ETF price proxies.

CAVEAT: `yfinance` is an unofficial, unsupported scrape of Yahoo Finance and
can break without notice. The credit ETFs (LQD, HYG, JNK, EMB, MBB) are PRICE
proxies for direction only — they are NOT spreads. The OAS series they sit
next to are end-of-day; the ETF prices are intraday. Don't conflate them.

Setup
-----
  1. Get a free FRED API key: https://fred.stlouisfed.org/docs/api/api_key.html
  2. Set it as an environment variable (the app never hardcodes it):
         export FRED_API_KEY="your_key_here"      # macOS / Linux
         setx FRED_API_KEY "your_key_here"        # Windows (new shell after)
  3. Install dependencies:
         pip install -r requirements.txt
  4. Run:
         streamlit run app.py

If FRED_API_KEY is missing the app still launches: the Yahoo-backed sections
work, and the FRED-backed tiles render a "data unavailable" state with a clear
setup message instead of crashing.

Each section function is self-contained — its tiles are defined right there as
small (label, id) lists, so adding or removing a tile is a one-line edit.
"""

import os
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

import pandas as pd
import streamlit as st
from fredapi import Fred
import yfinance as yf

# --------------------------------------------------------------------------- #
# Config
# --------------------------------------------------------------------------- #

CACHE_TTL = 15 * 60  # 15 minutes — fast reloads without hammering the APIs.

# Always pull a generous fixed window so changing the lookback only re-slices
# cached data instead of re-fetching. ~420 calendar days comfortably covers a
# 1Y (≈252 trading-day) view plus buffer for weekends/holidays/FRED lag.
FETCH_DAYS = 420

# Lookback selector -> number of trailing observations to show in sparklines.
LOOKBACKS = {"1M": 21, "3M": 63, "6M": 126, "1Y": 252}
DEFAULT_LOOKBACK = "3M"

# Pin the "last fetched" clock to US Eastern (US bond-market timezone) so it
# reads the same whether run locally or hosted on Streamlit Cloud (whose servers
# run in UTC). zoneinfo handles the EST/EDT daylight-saving switch automatically.
EASTERN = ZoneInfo("America/New_York")


# --------------------------------------------------------------------------- #
# Data layer  (cached; every fetch degrades to None on failure)
# --------------------------------------------------------------------------- #

def get_fred_key():
    """Read the FRED key from the environment or Streamlit secrets.

    Local dev: set the FRED_API_KEY environment variable.
    Streamlit Community Cloud: add FRED_API_KEY under the app's Settings -> Secrets
    (st.secrets), which is how hosted apps receive credentials. Returns None if
    unset/blank in both places.
    """
    key = os.environ.get("FRED_API_KEY")
    if not key:
        try:
            key = st.secrets["FRED_API_KEY"]
        except Exception:
            key = None
    return key or None


@st.cache_data(ttl=CACHE_TTL, show_spinner=False)
def fetch_fred_series(series_id, api_key, start_iso):
    """Fetch one FRED series as a clean pandas Series. None on any failure."""
    if not api_key:
        return None
    try:
        fred = Fred(api_key=api_key)
        s = fred.get_series(series_id, observation_start=start_iso)
        if s is None:
            return None
        s = s.dropna()
        return s if not s.empty else None
    except Exception:
        return None


@st.cache_data(ttl=CACHE_TTL, show_spinner=False)
def fetch_yahoo_history(ticker, start_iso):
    """Fetch a ticker's close-price history as a Series. None on any failure."""
    try:
        df = yf.Ticker(ticker).history(start=start_iso, auto_adjust=False)
        if df is None or df.empty or "Close" not in df:
            return None
        s = df["Close"].dropna()
        # Yahoo returns a tz-aware index; drop tz for clean, consistent charts.
        if getattr(s.index, "tz", None) is not None:
            s.index = s.index.tz_localize(None)
        return s if not s.empty else None
    except Exception:
        return None


@st.cache_data(ttl=CACHE_TTL)
def cache_stamp():
    """US Eastern timestamp captured when the cache (re)populates ≈ last fetch.

    The %Z renders the live abbreviation (EST or EDT) so the zone is explicit.
    """
    return datetime.now(EASTERN).strftime("%Y-%m-%d %H:%M:%S %Z")


def compute_spread(series_a, series_b):
    """Difference of two aligned series (a - b). None if either is missing."""
    if series_a is None or series_b is None:
        return None
    df = pd.concat([series_a, series_b], axis=1).dropna()
    if df.empty:
        return None
    return df.iloc[:, 0] - df.iloc[:, 1]


# --------------------------------------------------------------------------- #
# Presentation
# --------------------------------------------------------------------------- #
# Each "kind" defines how a tile formats its headline value, its day-over-day
# delta, what the sparkline plots, and the delta color semantics:
#   normal  -> up = green   (default)
#   inverse -> up = red     (used where "up" is risk-off: widening OAS, rising vol)
# Yields/spreads/OAS are quoted in basis points where rates desks expect them.

KINDS = {
    "yield":  dict(value=lambda c: f"{c:.2f}%",
                   delta=lambda c, p: f"{(c - p) * 100:+.0f} bps",
                   spark=lambda s: s,
                   color="normal"),
    "spread": dict(value=lambda c: f"{c * 100:+.0f} bps",
                   delta=lambda c, p: f"{(c - p) * 100:+.0f} bps",
                   spark=lambda s: s * 100,
                   color="normal"),
    "oas":    dict(value=lambda c: f"{c * 100:.0f} bps",
                   delta=lambda c, p: f"{(c - p) * 100:+.0f} bps",
                   spark=lambda s: s * 100,
                   color="inverse"),   # widening spread = risk-off = red
    "index":  dict(value=lambda c: f"{c:,.2f}",
                   delta=lambda c, p: f"{c - p:+.2f} ({(c / p - 1) * 100:+.1f}%)",
                   spark=lambda s: s,
                   color="normal"),
    "vol":    dict(value=lambda c: f"{c:,.2f}",
                   delta=lambda c, p: f"{c - p:+.2f} ({(c / p - 1) * 100:+.1f}%)",
                   spark=lambda s: s,
                   color="inverse"),   # rising vol = risk-off = red
    "price":  dict(value=lambda c: f"${c:,.2f}",
                   delta=lambda c, p: f"{c - p:+.2f} ({(c / p - 1) * 100:+.1f}%)",
                   spark=lambda s: s,
                   color="normal"),
    "usd_bn": dict(value=lambda c: f"${c:,.1f}B",
                   delta=lambda c, p: f"{c - p:+,.1f}B",
                   spark=lambda s: s,
                   color="normal"),
}


def render_tile(col, label, series, kind, lookback_n, *, recession_flag=False, caption=None):
    """Render one metric tile: headline + day-over-day delta + sparkline.

    A None/empty `series` renders a "data unavailable" tile rather than
    crashing the section. `recession_flag` adds an inversion warning when a
    curve spread's current level is negative.
    """
    fmt = KINDS[kind]
    with col:
        if series is None or len(series) == 0:
            st.metric(label, "—")
            st.caption("data unavailable")
            return

        cur = float(series.iloc[-1])
        delta_str = None
        if len(series) >= 2:
            prev = float(series.iloc[-2])
            if prev != 0 or kind in ("yield", "spread", "oas"):
                delta_str = fmt["delta"](cur, prev)

        st.metric(label, fmt["value"](cur), delta_str, delta_color=fmt["color"])
        st.line_chart(fmt["spark"](series.tail(lookback_n)), height=90)

        notes = []
        if recession_flag and cur < 0:
            notes.append("inverted — recession signal")
        if caption:
            notes.append(caption)
        if notes:
            st.caption(" · ".join(notes))


def section_header(title, latency):
    st.subheader(title)
    st.caption(latency)


# --------------------------------------------------------------------------- #
# Sections  (one function each — edit the tile lists inline to add/remove)
# --------------------------------------------------------------------------- #

def section_rates(fred_key, start_iso, lookback_n):
    section_header("1 · Rates & the curve", "end-of-day · FRED")

    # Treasury yields.
    yields = [("UST 3M", "DGS3MO"), ("UST 2Y", "DGS2"), ("UST 5Y", "DGS5"),
              ("UST 10Y", "DGS10"), ("UST 30Y", "DGS30")]
    fetched = {}
    cols = st.columns(len(yields))
    for col, (label, sid) in zip(cols, yields):
        s = fetch_fred_series(sid, fred_key, start_iso)
        fetched[sid] = s
        render_tile(col, label, s, "yield", lookback_n)

    # Curve spreads, computed from the yields above (recession-signal coloring).
    s_2s10s = compute_spread(fetched["DGS10"], fetched["DGS2"])
    s_3m10y = compute_spread(fetched["DGS10"], fetched["DGS3MO"])
    s_5s30s = compute_spread(fetched["DGS30"], fetched["DGS5"])
    cols = st.columns(3)
    render_tile(cols[0], "2s10s", s_2s10s, "spread", lookback_n, recession_flag=True)
    render_tile(cols[1], "3m10y", s_3m10y, "spread", lookback_n, recession_flag=True)
    render_tile(cols[2], "5s30s", s_5s30s, "spread", lookback_n)

    # Front-end anchors + real yield / inflation.
    anchors = [("SOFR", "SOFR", "yield"), ("Fed funds (EFFR)", "EFFR", "yield"),
               ("10Y real (TIPS)", "DFII10", "yield"),
               ("10Y breakeven", "T10YIE", "yield")]
    cols = st.columns(len(anchors))
    for col, (label, sid, kind) in zip(cols, anchors):
        render_tile(col, label, fetch_fred_series(sid, fred_key, start_iso), kind, lookback_n)


def section_credit(fred_key, start_iso, lookback_n):
    section_header("2 · Credit", "OAS end-of-day · FRED   |   ETF prices real-time · Yahoo")

    # Option-adjusted spreads (FRED).
    oas = [("IG OAS", "BAMLC0A0CM"), ("HY OAS", "BAMLH0A0HYM2"),
           ("EM OAS", "BAMLEMCBPIOAS")]
    cols = st.columns(3)
    for col, (label, sid) in zip(cols, oas):
        render_tile(col, label, fetch_fred_series(sid, fred_key, start_iso), "oas", lookback_n)

    # Real-time credit read — ETF prices (proxies, NOT spreads), intraday.
    st.markdown("**Real-time credit read** — ETF prices (proxies, not spreads)")
    etfs = [("LQD · IG", "LQD"), ("HYG · HY", "HYG"), ("JNK · HY", "JNK"),
            ("EMB · EM", "EMB"), ("MBB · MBS", "MBB")]
    cols = st.columns(len(etfs))
    for col, (label, ticker) in zip(cols, etfs):
        render_tile(col, label, fetch_yahoo_history(ticker, start_iso), "price", lookback_n)


def section_volatility(start_iso, lookback_n):
    section_header("3 · Volatility", "real-time · Yahoo")
    vols = [("MOVE · rates vol", "^MOVE"), ("VIX · equity vol", "^VIX")]
    cols = st.columns(2)
    for col, (label, ticker) in zip(cols, vols):
        render_tile(col, label, fetch_yahoo_history(ticker, start_iso), "vol", lookback_n)


def section_funding(fred_key, start_iso, lookback_n):
    section_header("4 · Funding & liquidity", "end-of-day · FRED")

    sofr = fetch_fred_series("SOFR", fred_key, start_iso)
    effr = fetch_fred_series("EFFR", fred_key, start_iso)
    sofr_effr = compute_spread(sofr, effr)

    cols = st.columns(3)
    render_tile(cols[0], "SOFR − EFFR", sofr_effr, "spread", lookback_n)
    render_tile(cols[1], "Reverse repo take-up", fetch_fred_series("RRPONTSYD", fred_key, start_iso),
                "usd_bn", lookback_n)
    render_tile(cols[2], "SOFR 30-day avg", fetch_fred_series("SOFR30DAYAVG", fred_key, start_iso),
                "yield", lookback_n)
    st.caption("Gap: CME Term SOFR and bilateral repo rates aren't on free FRED — "
               "30-day average SOFR shown as a readily-available stand-in.")


def section_cross_asset(start_iso, lookback_n):
    section_header("5 · Cross-asset context", "real-time · Yahoo")
    assets = [("Dollar index (DXY)", "DX-Y.NYB", "index"),
              ("Crude oil · WTI front", "CL=F", "price"),
              ("TLT · 20y+ UST", "TLT", "price"),
              ("SHY · 1–3y UST", "SHY", "price")]
    cols = st.columns(len(assets))
    for col, (label, ticker, kind) in zip(cols, assets):
        render_tile(col, label, fetch_yahoo_history(ticker, start_iso), kind, lookback_n)


# --------------------------------------------------------------------------- #
# App
# --------------------------------------------------------------------------- #

def main():
    st.set_page_config(page_title="Fixed Income Markets Dashboard", layout="wide")
    st.title("Live Fixed Income Markets Dashboard")

    with st.sidebar:
        st.header("Controls")
        lookback = st.radio("History lookback", list(LOOKBACKS),
                            index=list(LOOKBACKS).index(DEFAULT_LOOKBACK))
        if st.button("Refresh data now", use_container_width=True):
            st.cache_data.clear()
            st.rerun()
        st.caption(f"Data cached for {CACHE_TTL // 60} min. "
                   "FRED = end-of-day; Yahoo = intraday.")

    lookback_n = LOOKBACKS[lookback]
    fred_key = get_fred_key()
    start_iso = (date.today() - timedelta(days=FETCH_DAYS)).isoformat()

    st.caption(f"Data last fetched: {cache_stamp()} · lookback {lookback}")

    if not fred_key:
        st.warning(
            "**`FRED_API_KEY` is not set.** The FRED-backed sections (rates, "
            "credit OAS, funding) will show *data unavailable*. To enable them:\n\n"
            "1. Get a free key: https://fred.stlouisfed.org/docs/api/api_key.html\n"
            "2. **Local:** `export FRED_API_KEY=\"your_key\"` and restart the app.\n"
            "3. **Streamlit Cloud:** add `FRED_API_KEY` under the app's Settings -> Secrets.\n\n"
            "The Yahoo-backed sections (volatility, credit ETFs, cross-asset) work regardless."
        )

    section_rates(fred_key, start_iso, lookback_n)
    st.divider()
    section_credit(fred_key, start_iso, lookback_n)
    st.divider()
    section_volatility(start_iso, lookback_n)
    st.divider()
    section_funding(fred_key, start_iso, lookback_n)
    st.divider()
    section_cross_asset(start_iso, lookback_n)


if __name__ == "__main__":
    main()
