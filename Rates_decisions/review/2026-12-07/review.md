# Rates Decisions — PM review 2026-12-07

Verdict: **REVISE** — candidate `0205eeab225a` (09:10 ET), reviewer `independent-pm`, operator `rates-decisions-writer`.

## Why

Two material errors in the BoC audit fields:

1. **boc-h4 `data.previous` / `reason`** — says September CPI was 2.6% and headline "advanced 0.5pp". StatCan's 16 Nov Daily says October CPI rose 3.1% y/y, "matching its 3.1% increase in September"; the project's FxStreet calendar also stores previous 3.1. The jump was 0.0pp, not 0.5pp.
2. **boc-h5 `data.previous`** — says "Q2 +0.9% q/q unrevised", contradicting its own `data.actual` ("Q2 revised +1.0%") and StatCan ("revised from 0.8% to 1.0%").

## Verified

- Hash: `0205eeab...` matches `candidate.sha256`; candidate bytes == `data/current.json`; structural flags `[]`; `publish.py --check` clean.
- Official policy: Fed held 3.75–4.00% on 28 Oct (Cook, Hammack dissented for +25bp); next meeting 8–9 Dec with SEP. BoC raised 25bp to 2.50% on 28 Oct; next announcement 9 Dec 09:45 ET.
- Pricing at 09:34 ET (28 min after the 09:06:14 snapshot): Kalshi Fed 97.54% hike vs candidate 97.51%; Kalshi BoC 93.60/5.42/0.99 exactly matches. Polymarket drifted <1pp per bucket after its later prints — post-snapshot repricing (minor).
- Drivers: BLS −6,000 / 4.0% / +0.2% AHE / −78k revisions; BEA core PCE +0.3 m/m, +3.3 y/y; ISM services 55.8 (orders 61.9, prices 68.5); StatCan LFS +24,000 total (+47,000 FT, −23,000 PT), 6.4%; GDP +0.5% q/q. boc-h1 market validation reproduces on Kalshi candles: 0.53/0.54 at 12:00 ET → 0.80/0.82 at 13:00 ET on 24 Nov, 5,570 contracts.
- Freshness: 24 minutes at review time (<90).
- Decision usefulness: titles ≤12 words, summaries ≤22 words, no duplicated data numbers.

## Minor / next cycle

- fed-h1 previous core PCE 3.2% vs calendar 3.1%.
- fed-d1 previous u-rate 4.0% vs calendar 4.1%.
- Polymarket Fed/BoC drift after frozen as_of (<1pp).
- Fed poll linked via investing.com; label "Reuters (via Investing.com)".
- BoC "6/6 Big-6 banks" not in the linked Reuters/Kitco article; 24/30 is verified.
- boc-h2 merges 10 Nov deliberations into the 28 Oct statement card.
- Dec 14 CAD CPI calendar row links the October release instead of a schedule page.

No escalation: no field has been major/must_fix for two consecutive prior rounds (4 Dec major was boc-h6 `data.actual`, now fixed; 2 Dec had no majors).
