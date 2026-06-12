# Claude Code Prompt: Live Fixed Income Markets Dashboard (Streamlit)

Paste the prompt below into Claude Code.

---

Build a live fixed income markets dashboard as a Streamlit app in Python. This is for a fixed income generalist who needs rates, the curve, credit, volatility, funding, and cross-asset context at a glance.

**Architecture:** Use a hybrid free-data approach. Use FRED (via the `fredapi` library) as the backbone for end-of-day rates, credit spreads, breakevens, and funding data. Use Yahoo Finance (via `yfinance`) for the things FRED lacks or that benefit from intraday freshness: the MOVE index, VIX, dollar and oil futures, and credit ETF proxies. Read the FRED API key from an environment variable `FRED_API_KEY` (do not hardcode it); if the key is missing, show a clear setup message in the app rather than crashing.

**Layout:** Organize the dashboard top-down into five sections, each as a labeled group of metric tiles. Each tile shows the current value, the day-over-day change (absolute and where relevant in basis points), and a small sparkline or line chart of recent history. Use `st.columns` for tile layout and `st.metric` for the headline numbers with delta coloring. Add a sidebar control to select the history lookback window (1M, 3M, 6M, 1Y, default 3M) and a manual refresh button. Cache data fetches with `st.cache_data` and a sensible TTL (e.g. 15 minutes) so reloads are fast and don't hammer the APIs.

**Section 1 — Rates and the curve (FRED):**
- Treasury yields: 3M (`DGS3MO`), 2Y (`DGS2`), 5Y (`DGS5`), 10Y (`DGS10`), 30Y (`DGS30`)
- Curve spreads, computed from the above: 2s10s (`DGS10` − `DGS2`), 3m10y (`DGS10` − `DGS3MO`), 5s30s (`DGS30` − `DGS5`). Display these in basis points and color invert as a recession signal.
- Front-end anchors: SOFR (`SOFR`), effective fed funds (`EFFR` or `DFF`)
- Real yield and inflation: 10Y TIPS real yield (`DFII10`), 10Y breakeven inflation (`T10YIE`)

**Section 2 — Credit (FRED for spreads, Yahoo for real-time ETF proxies):**
- IG OAS: ICE BofA US Corporate (`BAMLC0A0CM`)
- HY OAS: ICE BofA US High Yield (`BAMLH0A0HYM2`)
- EM hard-currency spread: ICE BofA EM Corporate Plus (`BAMLEMCBPIOAS`)
- ETF proxies for real-time direction (Yahoo): `LQD` (IG), `HYG` and `JNK` (HY), `EMB` (EM), `MBB` (agency MBS). Show these as a separate "real-time credit read" row of price tiles since they update intraday while the OAS series are end-of-day.

**Section 3 — Volatility (Yahoo):**
- MOVE index (`^MOVE`) — Treasury implied vol, the headline rates-vol tile
- VIX (`^VIX`) — equity vol cross-check

**Section 4 — Funding and liquidity (FRED):**
- SOFR − EFFR spread (computed)
- Fed reverse repo take-up (`RRPONTSYD`)
- Term SOFR or repo rate if readily available; otherwise note as a gap

**Section 5 — Cross-asset context (Yahoo):**
- Dollar index (`DX-Y.NYB`)
- Crude oil front-month (`CL=F`)
- Long-bond ETF `TLT` and short `SHY` for a quick duration-direction read

**Build constraints:**
- Handle missing or stale data gracefully: wrap every fetch in error handling, and if a series fails, render the tile with a "data unavailable" state rather than crashing the whole app.
- FRED series are daily and may lag a day or two; label each section with its data latency (e.g. "end-of-day, FRED" vs "real-time, Yahoo") so the user knows what they're looking at.
- Add a timestamp showing when data was last fetched.
- Note in a comment that `yfinance` is an unofficial, unsupported API that can break, and that the credit ETFs are price proxies, not spreads.
- Keep it to a single `app.py` plus a `requirements.txt` (`streamlit`, `fredapi`, `yfinance`, `pandas`). Include brief setup instructions in a comment block at the top: how to get a free FRED API key, set the env var, install deps, and run with `streamlit run app.py`.

Make the code clean and well-commented, structured with small functions per section so it's easy for me to add or remove tiles later.

---

## Notes before running

- **Verify FRED series IDs if a fetch returns empty.** The IDs above should be current, but FRED occasionally renames series. If any tile comes back empty, confirm the ID in the FRED search box first.
- **Have Claude Code actually run the app.** Since this depends on live external APIs, ask it to run the app and fix any failing fetches before considering the task done, rather than just generating code that looks correct.
