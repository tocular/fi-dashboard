# Dashboard Metrics — A Plain-English Guide

A friendly tour of every number on the dashboard, written for people who don't
live in fixed income. Each entry says **what it is** and **how to read it**.

---

## First, four ideas that unlock everything else

- **Yield** = the annual return you earn for lending money (e.g. buying a bond).
  A "4.5% 10-year Treasury" pays you ~4.5% a year for lending to the US
  government for 10 years.
- **Bond prices and yields move in opposite directions.** If yields go *up*,
  existing bond prices go *down*, and vice-versa. (A new bond paying 5% makes
  your old 4% bond worth less.) This is why a falling bond ETF often just means
  yields rose.
- **Basis point (bp)** = one hundredth of a percent. 100 bps = 1.00%. Rates
  people quote small moves in bps: "the 10-year sold off 8 bps" means its yield
  rose 0.08%.
- **Spread** = the *difference* between two rates. Almost every "signal" in
  fixed income is a spread: curve spreads, credit spreads, funding spreads. When
  a spread **widens**, the gap is growing; when it **tightens**, it's shrinking.

A recurring theme below: **"risk-on"** = investors feel confident (buy risky
stuff), **"risk-off"** = investors are scared (flee to safety).

---

## Section 1 — Rates and the curve

The Treasury market is the foundation everything else is priced off of. These
are the yields on US government debt at different lengths of time.

### Treasury yields: 3M, 2Y, 5Y, 10Y, 30Y
- **What:** The yield on US government bonds maturing in 3 months, 2 years, 5,
  10, and 30 years. Together they form **"the yield curve."**
- **How to read it:** Short maturities (3M, 2Y) mostly track what the **Fed** is
  doing with interest rates. Long maturities (10Y, 30Y) reflect the market's
  view on long-run **growth and inflation**. Rising yields = the market wants
  more compensation to lend (often stronger growth or more inflation, or just
  more bond supply); falling yields = the opposite, or a flight to safety.

### Curve spreads: 2s10s, 3m10y, 5s30s
- **What:** The yield curve's *shape*, measured as differences. **2s10s** =
  10-year minus 2-year. **3m10y** = 10-year minus 3-month. **5s30s** = 30-year
  minus 5-year. Shown in basis points.
- **How to read it:** Normally the curve slopes **up** (longer = higher yield),
  so these are positive. When a spread goes **negative**, the curve is
  **"inverted"** — short rates are higher than long rates. An inverted **2s10s**
  or **3m10y** has historically preceded most US recessions, which is why the
  dashboard flags inversion as a recession signal. A spread that's **steepening**
  (rising) often signals expectations of growth or rate cuts ahead; **flattening**
  (falling toward zero) signals the opposite.

### SOFR and Fed funds (EFFR)
- **What:** The two key **overnight** interest rates — the cost of borrowing
  cash for a single night. **SOFR** (Secured Overnight Financing Rate) is for
  *secured* loans backed by Treasuries; it replaced LIBOR. **EFFR** (Effective
  Federal Funds Rate) is the *unsecured* rate banks charge each other, and it's
  the rate the **Fed directly targets**.
- **How to read it:** These two basically tell you **where the Fed has set
  policy** right now. They move in steps when the Fed hikes or cuts. Think of
  them as the anchor for the entire short end of the curve.

### 10Y real yield (TIPS) and 10Y breakeven inflation
- **What:** A nominal 10-year yield can be split into two pieces. The **real
  yield** (from TIPS, inflation-protected bonds) is your return *after*
  stripping out inflation. The **breakeven** is the leftover piece: nominal
  minus real = the inflation rate the market *expects* on average over 10 years.
- **How to read it:** **Breakeven** is the market's inflation forecast — rising
  breakevens mean investors expect more inflation. **Real yield** is closer to
  the "true" cost of money and a key driver of stocks, gold, and the dollar;
  higher real yields tend to pressure risky assets.

---

## Section 2 — Credit

How much extra yield risky borrowers (companies, emerging markets) pay over the
"risk-free" US government. This is the market's fear-and-greed gauge for lending.

### OAS spreads: IG, HY, EM
- **What:** **OAS** (option-adjusted spread) is the *extra* yield, in basis
  points, that a bond pays **above Treasuries** to compensate you for the risk
  it won't be repaid. **IG** = investment grade (financially solid companies).
  **HY** = high yield, a.k.a. "junk" (riskier companies). **EM** = emerging-market
  borrowers.
- **How to read it:** This is the cleanest risk-on/risk-off meter on the board.
  **Wider** spreads = investors are nervous and demanding more to take credit
  risk (bad news, stress). **Tighter** spreads = confidence, easy conditions.
  HY moves more than IG; EM reacts to global risk and the dollar. A sudden
  widening across all three is a classic stress warning.

### Credit ETFs: LQD, HYG, JNK, EMB, MBB
- **What:** Exchange-traded funds that hold baskets of these bonds, so they
  trade live during the day (the OAS series above only update end-of-day).
  **LQD** = investment-grade corporates. **HYG** and **JNK** = high-yield/junk.
  **EMB** = emerging-market bonds. **MBB** = mortgage-backed securities.
- **How to read it:** These are **prices**, not spreads — use them for *intraday
  direction*, not levels. Price **up** = credit feeling good (and/or yields
  falling); price **down** = credit selling off (and/or yields rising). Caveat:
  a bond ETF's price reflects *both* interest-rate moves and credit moves, so
  it's a quick read, not a precise spread measurement.

---

## Section 3 — Volatility

How jumpy each market is. Volatility gauges are "insurance prices" — they rise
when people pay up to protect themselves.

### MOVE index
- **What:** The bond market's fear gauge — expected volatility of US Treasury
  yields over the next month. Think "the VIX, but for bonds."
- **How to read it:** **High/rising MOVE** = the rates market is stressed and
  uncertain (often during Fed surprises, banking scares, or debt-ceiling
  drama). **Low MOVE** = calm. Because Treasuries underpin everything, a spiking
  MOVE tends to spill into credit and stocks. (On the dashboard, *rising* vol is
  colored red because it usually means trouble.)

### VIX
- **What:** The famous equity "fear index" — expected volatility of the S&P 500
  over the next month.
- **How to read it:** **High VIX** = stock-market fear; **low VIX** = complacency.
  Here it's a cross-check: if MOVE is spiking but VIX is calm (or vice-versa),
  the stress may be contained to one market.

---

## Section 4 — Funding and liquidity

The plumbing. This is about whether cash is flowing smoothly through the
financial system, or seizing up.

### SOFR − EFFR spread
- **What:** The gap between the secured overnight rate (SOFR) and the unsecured
  one (EFFR), in basis points.
- **How to read it:** Normally tiny and boring — that's healthy. A **sudden
  widening** can flag **funding stress** (cash getting expensive or scarce),
  often around quarter-end or in a crunch. Worth a glance precisely *because* it
  should be quiet.

### Reverse repo (RRP) take-up
- **What:** How much cash money-market funds park **overnight at the Fed** when
  they have nowhere better to put it (in billions of dollars).
- **How to read it:** A **high** number = there's a *lot* of excess cash
  sloshing around the system (very loose conditions). A number **draining toward
  zero** = that excess liquidity is being pulled out — a slower-burning signal
  that the era of "money everywhere" is ending and funding could get tighter.

### SOFR 30-day average
- **What:** A smoothed, 30-day average of SOFR, used as a reference in many
  floating-rate loans.
- **How to read it:** Cuts through daily noise to show the **trend** in
  overnight funding costs. Mostly a stand-in here — true CME "Term SOFR" and
  bilateral repo rates aren't available on the free data source.

---

## Section 5 — Cross-asset context

Bonds don't trade in a vacuum. These four tiles give quick context from outside
fixed income.

### Dollar index (DXY)
- **What:** The value of the US dollar against a basket of major currencies
  (euro, yen, pound, etc.).
- **How to read it:** A **stronger dollar** often goes with **risk-off** /
  tighter global financial conditions and pressures emerging markets and
  commodities. A **weaker dollar** tends to accompany risk-on, easier conditions.

### Crude oil (WTI front-month)
- **What:** The price of a barrel of US benchmark oil for near-term delivery.
- **How to read it:** A real-time read on **inflation and growth**. Spiking oil
  feeds inflation fears (which can push yields up); collapsing oil can signal
  weakening demand/growth.

### TLT (long Treasuries) vs SHY (short Treasuries)
- **What:** Two Treasury ETFs. **TLT** holds 20+ year bonds; **SHY** holds 1–3
  year bonds.
- **How to read it:** This pair is a quick **"where's the move?"** check. TLT is
  highly sensitive to rate changes (long **duration**), so it swings a lot; SHY
  barely moves. If TLT is dropping hard while SHY is flat, the action is in
  **long-term** yields (growth/inflation/supply story) rather than Fed policy.
  Remember the inverse rule: TLT **up** means long-term yields **fell**.

---

## A 10-second cheat sheet

| You see... | Usually means... |
|---|---|
| Credit spreads (IG/HY/EM OAS) **widening** | Risk-off — investors getting nervous |
| Credit spreads **tightening** | Risk-on — confidence, easy conditions |
| Curve (2s10s, 3m10y) turning **negative** | Inversion — historical recession warning |
| **MOVE / VIX** spiking | Stress — markets paying up for protection |
| **Dollar** strengthening sharply | Tighter global conditions, often risk-off |
| **Reverse repo** draining toward zero | Excess system liquidity being pulled out |
| **TLT** down a lot, **SHY** flat | The move is in long-end yields, not the Fed |

---

*Data note: FRED series (rates, OAS, funding) are end-of-day and can lag a day
or two; Yahoo series (ETFs, MOVE, VIX, dollar, oil) update intraday. The
dashboard labels each section accordingly. The credit ETFs are price proxies,
not actual spreads.*
