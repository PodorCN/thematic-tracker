# PM review — 2026-12-14 (REVISE)

- candidate sha256: `8f06145d6a0001bbae28527ec88f978afbeab73cc52b75a8b9822e4fcd119bac`
- reviewer: independent-pm · operator: rates-decisions-writer · reviewed 09:39 ET
- hash check: OK · `data/current.json` identical · structural flags: none · `publish.py --check`: valid

## Checks

| check | result |
|---|---|
| official_policy | pass |
| pricing | **fail** |
| drivers | pass |
| market_validation | **fail** |
| freshness | pass |
| decision_usefulness | pass |

## Blocking findings

1. **major — `meetings.boc.pricing.note`, `notes`.** BlueGamma CORRA OIS is quoted as
   "20% hike / 80% hold, +5bp, 9.2pp hike gap". The page at its own as_of
   (2026-12-14T14:13:30Z = 09:13:30 ET, six minutes *before* the freeze) prints
   **88% hold / 12% hike, +3bp** from the stale 2.50% anchor → the gap to Kalshi's
   10.84% hike is **−1.2pp**, not +9.2pp. The 11 Dec candidate itself recorded 24/76,
   so 20/80 matches no reading. Fix both the note and the `notes` echo.
2. **major — `drivers.fed.dovish[0].market_validation`.** "0.64 at the 11 Dec close"
   is wrong (11 Dec closed 0.72; 0.64 was 11 Dec 09:00 ET / the 10 Dec close), and
   "0.755 … after the post-CPI pop fully faded" contradicts the pricing block
   (hike 78.17% vs 66.01% on 11 Dec, 0.755 above the 0.74 post-print high). Third
   round on this field; date every leg against the candle and drop the "faded" claim.

## Minor (next cycle)

- `meetings.fed.pricing.note`: "0.64 (11 Dec 12:00 ET)" → 0.67 at 12:00 ET; end points 0.73/0.74 (15:00/16:00 ET) reproduce.
- `drivers.boc.dovish[0].data.previous`: October core average 2.0% → median 2.0 / trim 1.8, average 1.9.
- `drivers.boc.dovish[0].market_validation`: 2y GoC 3.110% is −4bp vs the BoC benchmark 3.15% (11 Dec); the −6.6bp implies a 3.176% reference; label via Reuters and date it.
- `drivers.boc.dovish[0].data.forecast`: 2.6% y/y consensus verifies; −0.4% m/m and trim 1.9% unreproducible; bare "(Reuters poll)" should be a via-labelled link.

## Verified

- FOMC 9 Dec: +25bp to 4.00–4.25%, 12-0 vote; SEP 2027 median 4.6% (CT 4.6–4.9%), 2026 4.1%, longer run 3.4%, 2027 core PCE 2.7% (Sep 2.5%), PCE 2.4% (Sep 2.3%), GDP 2.9/2.5, U 4.1/4.2.
- BoC 9 Dec: +25bp to 2.75% (Bank Rate 3.00%, deposit 2.70%); Q3 2.2%, 2.4% over first three quarters after revisions, less slack, Oct CPI 3.1% (2.2% ex-gas), Q4 tariff drag, next date 27 Jan 2027 with MPR.
- StatCan 14 Dec Nov CPI: 2.4% y/y (from 3.1%), −0.6% m/m (largest fall since Dec 2022), 2.0% ex-gasoline, median 2.0%, trim 1.7%, gasoline −13.6% m/m / +11.1% y/y.
- BLS Nov CPI (10 Dec): −0.1% m/m, 3.7% y/y, core +0.2% / 2.9% y/y.
- Kalshi at 09:19 ET and again at 09:28 ET: Fed 0.755/0.015/0.205/0.005/0.005 → 78.17/20.81/1.02; BoC HOLD 0.895 / H25 0.105 → 10.84/88.18/0.99 (live 09:28 book widened to 0.88/0.91 and 0.09/0.13 → 87.75/11.27/0.98, ≤0.5pp, no repricing).
- Polymarket 14:27:50Z: Fed 77.53/21.19/1.28, BoC 11.28/87.48/1.24 (frozen 77.50/21.21/1.28 and 11.28/87.48/1.24).
- BlueGamma SOFR 74% hike, +18bp, 3.88% anchor (as_of 13:51:02Z) — reproduces.
- Scores: Fed drivers +7 / market 7.27 / composite 7.13 (strong hike lean); BoC +2 / 0.78 / 1.39 (hold).
- Calendar: PPI 15 Dec 08:30 (BLS schedule), Macklem "Financial stability in the age of AI" 15 Dec 14:35 ET, retail sales 16 Dec 08:30, FOMC 26–27 Jan (decision 27 Jan 14:00), BoC 27 Jan 09:45.
- Consensus: CNBC Fed Survey (29 respondents, two-thirds see a follow-up in Jan or Mar, 2027 year-end 4.3%); CMT bank calls (CIBC/NBC pause, Scotiabank three hikes to March, RBC two more).
- Freshness: as_of 09:19:57 ET, review 09:39 ET → 19 minutes.

No escalation: neither of the two prior rounds carried a major on any field.
