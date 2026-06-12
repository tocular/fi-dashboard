# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Status

Greenfield. The authoritative spec is `fi_dashboard_claude_code_prompt.md`. The implementation is a single `app.py` plus `requirements.txt` — build/extend from the spec, and read the spec before changing data wiring (it lists every series ID and ticker the dashboard depends on).

## What this is

A live fixed income markets dashboard (Streamlit, Python) for a fixed income generalist — rates, the curve, credit, volatility, funding, and cross-asset context at a glance.

`METRICS_GUIDE.md` is a plain-English explainer of every metric and how to interpret it (written for non-specialists).

## Commands

The project uses a local `.venv` (created to avoid a pandas-major conflict with other globally-installed packages on this machine — a clean venv resolves to pandas 3.x, which the app is verified against).

```bash
python3 -m venv .venv && source .venv/bin/activate   # first time; thereafter just activate
pip install -r requirements.txt                      # streamlit, fredapi, yfinance, pandas
export FRED_API_KEY=...                               # free key: https://fred.stlouisfed.org/docs/api/api_key.html
streamlit run app.py
```

Without activating, call binaries directly: `.venv/bin/streamlit run app.py`, `.venv/bin/python ...`.

The spec explicitly requires actually running the app and fixing failing live fetches before considering work done — not just producing code that looks correct. External APIs are the main failure surface; verify against them.

## Architecture

**Hybrid free-data approach** — the core design decision, and the thing to preserve when editing:

- **FRED (`fredapi`)** is the backbone for end-of-day series: treasury yields, credit OAS spreads, breakevens, real yields, funding rates. Daily data that may lag a day or two.
- **Yahoo Finance (`yfinance`)** fills what FRED lacks or what benefits from intraday freshness: `^MOVE`, `^VIX`, dollar/oil futures, and credit-ETF price proxies.

These two latencies must not be conflated in the UI. Each section is labeled with its source and latency ("end-of-day, FRED" vs "real-time, Yahoo"), and the credit ETFs are presented as a separate "real-time credit read" row because they are *prices, not spreads* — the OAS series they sit next to are end-of-day.

**Layout** — five top-down sections, each a labeled group of `st.metric` tiles in `st.columns`. Each tile shows current value, day-over-day change (absolute, and bps where relevant), and a sparkline of recent history:

1. **Rates & curve** (FRED) — yields 3M/2Y/5Y/10Y/30Y; computed spreads 2s10s, 3m10y, 5s30s shown in bps with inverted coloring as a recession signal; SOFR/EFFR front-end anchors; 10Y TIPS real yield and 10Y breakeven.
2. **Credit** (FRED OAS + Yahoo ETF proxies) — IG/HY/EM OAS from FRED; `LQD`/`HYG`/`JNK`/`EMB`/`MBB` as the real-time price read.
3. **Volatility** (Yahoo) — `^MOVE` (headline rates vol), `^VIX` (equity cross-check).
4. **Funding & liquidity** (FRED) — computed SOFR−EFFR spread, reverse-repo take-up.
5. **Cross-asset** (Yahoo) — dollar index, crude front-month, `TLT`/`SHY` duration read.

Sidebar controls: lookback selector (1M/3M/6M/1Y, default 3M) and a manual refresh. Data fetches are cached with `st.cache_data` and a sensible TTL (~15 min). Show a last-fetched timestamp.

## Conventions

- **Structure as small functions per section** so tiles are easy to add or remove. This is an explicit requirement, not a stylistic preference.
- **Per-tile graceful degradation.** Wrap every fetch in error handling; a failed series renders a "data unavailable" tile rather than crashing the app. Treat missing/stale data as a normal state.
- **Missing `FRED_API_KEY`** shows a clear in-app setup message — never a crash, never a hardcoded key.
- **Curve spreads and the SOFR−EFFR spread are computed** from their component series, not fetched directly.
- Keep the `yfinance`-is-unofficial-and-can-break caveat (and the ETFs-are-proxies-not-spreads note) in a comment where it lives now.
- If a FRED tile returns empty, suspect a renamed series ID first — confirm in FRED search before assuming a code bug.
