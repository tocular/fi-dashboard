# Live Fixed Income Markets Dashboard

A single-screen Streamlit dashboard for a fixed income generalist — rates, the
curve, credit, volatility, funding, and cross-asset context at a glance. Data
comes from two free sources: **FRED** (end-of-day rates, credit spreads,
breakevens, funding) and **Yahoo Finance** (intraday MOVE/VIX, the dollar, oil,
and credit-ETF price proxies).

New to the metrics? See **[`METRICS_GUIDE.md`](METRICS_GUIDE.md)** (also compiled
to PDF) for a plain-English explanation of every tile and how to read it.

## Sections

1. **Rates & the curve** — UST 3M/2Y/5Y/10Y/30Y, curve spreads (2s10s, 3m10y,
   5s30s), SOFR/EFFR, 10Y real yield and breakeven inflation.
2. **Credit** — IG/HY/EM option-adjusted spreads, plus LQD/HYG/JNK/EMB/MBB as a
   real-time ETF read.
3. **Volatility** — MOVE (rates vol) and VIX (equity vol).
4. **Funding & liquidity** — SOFR−EFFR spread, reverse-repo take-up, 30-day SOFR.
5. **Cross-asset** — dollar index, crude oil, TLT vs SHY duration read.

## Run locally

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export FRED_API_KEY="your_key"   # free: https://fred.stlouisfed.org/docs/api/api_key.html
streamlit run app.py
```

Without a key the app still runs — the Yahoo-backed sections work and the FRED
tiles show a clear setup message.

## Deploy on Streamlit Community Cloud

1. Push this repo to GitHub (done — see below).
2. Go to [share.streamlit.io](https://share.streamlit.io), click **New app**,
   and select this repo, branch `main`, and main file `app.py`.
3. Under **Advanced settings -> Secrets**, add your FRED key in TOML form:
   ```toml
   FRED_API_KEY = "your_key_here"
   ```
4. Deploy. The app reads the key from `st.secrets` automatically when hosted.

## Notes

- `yfinance` is an unofficial, unsupported API that can break without notice;
  the credit ETFs are **price proxies, not spreads**.
- FRED series are end-of-day and may lag a day or two; Yahoo updates intraday.
  Each section is labeled with its source and latency.
- Data is cached for 15 minutes (`st.cache_data`); the sidebar has a manual
  refresh and a lookback selector (1M/3M/6M/1Y).
