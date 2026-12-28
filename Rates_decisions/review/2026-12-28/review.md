# PM review — Rates_decisions snapshot 2026-12-28

- verdict: **APPROVED**
- candidate: `7728e8facfd920ea1917debb776da0874f16456e6b07c3bb3d263a3fa6b362a1` (matches `candidate.sha256`, matches canonical `data/current.json`)
- reviewer: independent-pm — operator: rates-decisions-writer
- structural flags: none

## Checks
official_policy pass · pricing pass · drivers pass · market_validation pass · freshness pass · decision_usefulness pass

## What reproduced
- Kalshi Jan-27 Fed ladder at 14:05-14:07Z: H25 0.885 (0.88/0.89), H26 0.015, H0 0.105, C25 0.005, C26 0.005 → raw 1.015 → 88.67 / 10.35 / 0.98, expected 4.347% (+22.2bp).
- Kalshi Jan-27 BoC ladder at 14:01-14:06Z: HOLD 0.885, H25 0.115, H25P 0.005, C25 0.005, C25P 0.005 → raw 1.015 → 11.82 / 87.19 / 0.99, expected 2.780% (+3.0bp).
- Polymarket at 14:04Z (Fed) / 14:02Z (BoC): 89/10/1 and 12/88/0, raw sums 1.0075 / 1.0085.
- Scores: Fed 10 / 6.75 / 8.56 / 7.5 / 8.19 / 7.47; BoC 2 / 0.00 / 0.89 / 0.0 / 0.58 / 0.29.
- Official policy: Dec 9 FOMC +25bp to 4.00-4.25% on 12-0 (federalreserve.gov); Dec SEP 2027 4.6% median, CT 4.6-4.9, 2027 core PCE 2.7%, PCE 2.4%; BoC +25bp to 2.75% (Bank Rate 3%, deposit 2.70%) and the Dec 23 deliberations' clear consensus.
- Second venues: BlueGamma SOFR OIS 77/23 +19bp with 24 Dec footer at capture; CORRA 9/91 +2bp (24 Dec); CME FedWatch ~85% (Reuters 24 Dec, Seoul Economic Daily 28 Dec); newsfailures.com 85% on 28 Dec.
- Calendar: FOMC minutes Dec 30; BLS Jan 8 employment, Jan 13 CPI; StatCan Canada CPI Jan 18; BoC BOS/CSCE Jan 18; Fed Jan 26-27, BoC Jan 27; TSX closed Dec 28 in lieu of Boxing Day.

## Findings
Seven `minor` only (see pm-review.json): two prior-round fixes confirmed, five next-cycle notes (FedWatch URLs still missing, Dec 15 Macklem qualifier dropped from notes, BoC holiday-calendar attribution, post-as_of venue drift, 0.98 vs 0.99 display rounding). No critical or major finding; no escalation.
