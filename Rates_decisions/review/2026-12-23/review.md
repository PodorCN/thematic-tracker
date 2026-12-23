# PM review — 2026-12-23 (REVISE)

- candidate sha256: `04355e5466032db6657498e10940dc42a3a33ef87b7d5ec5f4ab2f0c1859cd7f`
- reviewer: independent-pm · operator: rates-decisions-writer · reviewed 09:36 ET
- hash check: OK · `data/current.json` blob identical · structural flags: none · `publish.py --check`: valid

## Checks

| check | result |
|---|---|
| official_policy | pass |
| pricing | **fail** |
| drivers | **fail** |
| market_validation | **fail** |
| freshness | pass |
| decision_usefulness | pass |

## Blocking findings

1. **major — `meetings.fed.pricing.note`, `drivers.fed.hawkish[4].market_validation`.**
   Both say the Kalshi Jan-27 +25bp leg was **0.815 mid at the 21 Dec snapshot**.
   The 21 Dec frozen candidate recorded **0.845** (its own note: "0.815 mid at the
   18 Dec snapshot, 0.845 mid at 09:10 ET"); Kalshi 1-min candles confirm 0.84/0.85
   at 14:04–14:12Z on 21 Dec. The two-day move is +2.0pp, not +5.0pp, and the note
   contradicts the same document's `notes` ("83.9% to 85.9%"). Same class of
   mis-dated leg that triggered the 2026-12-14 REVISE.
2. **major — `drivers.fed.hawkish[4].data.forecast`, `.delta_label`.** The Nov PCE
   card's forecast is the actual: "Headline +0.1% m/m / 3.7% y/y". Dow Jones polled
   headline **unchanged (0.0% m/m)** and +3.7% y/y, so +0.1% m/m was a 0.1pp beat
   and "in line m/m" is wrong for the headline (only core m/m was in line). Fix the
   forecast and the delta label; surprise=0 rests on a wrong comparison.

## Minor (next cycle)

- `meetings.boc.pricing.*`: Kalshi BoC ladder re-priced **after** the snapshot — at
  09:28 ET HOLD 0.88/0.91, H25 0.11/0.13 → 12.1% hike vs 10.29% frozen (+1.8pp,
  ≤10pp). Page repriced post-snapshot; re-fetch with the latest as_of next round.
- `meetings.fed.pricing.note`, `notes`: BlueGamma SOFR now prints 83/17, +21bp
  (same header/footer) vs the cited 82/18, +20bp; gap to Kalshi 2.9pp not 3.9pp.
- `drivers.boc.hawkish[0].market_validation`: "0.79 at the 9 Dec close" is the last
  trade (book 0.75/0.78, mid 0.765); "0.73–0.74 through 11 Dec" vs book 0.72/0.73.
- `notes`: CME FedWatch figures still lack a URL (verifies via Reuters this round).

## Verified

- FOMC 9 Dec: +25bp to 4.00–4.25%, 12-0 vote, ample reserves; SEP 2027 median 4.6%
  (CT 4.6–4.9), 2027 core PCE 2.7% (Sep 2.5%), PCE 2.4% (Sep 2.3%), 2026 4.1%;
  Oct 28 held 3.75–4.00 on a 10-2 vote.
- BoC 9 Dec: +25bp to 2.75% (Bank Rate 3.00%, deposit 2.70%); 2.2% Q3, 2.4% over
  first three quarters after upward revisions, less slack, Q4 tariff drag, next
  27 Jan 2027 with MPR.
- BEA Nov PCE: +0.1% m/m / 3.8% y/y, core +0.2% / 3.4% (highest since Nov 2023;
  Oct revised 3.9% / 3.3%); Q3 GDP third estimate unrevised 4.3% (PCE 2.2%, core 2.6%).
- Census Nov retail 0.0% m/m, +6.2% y/y, control +0.7%, gasoline stations −5.3%;
  BLS Nov CPI −0.1% / 3.7%, core +0.2% / 2.9%; StatCan Nov CPI 2.4% / −0.6% m/m;
  StatCan Oct GDP +0.2% (Sep −0.3%), Nov advance −0.1%.
- Williams 15 Dec: 2% only in 2029 (2.5% 2027, 2.25% 2028), further tightening likely.
- Kalshi at candidate as_of (14:12Z): Fed H25 0.86/0.87, H0 0.13/0.14, H26 0.01/0.02
  → 85.85/13.17/0.98, +21.5bp to 4.340%; BoC HOLD 0.90/0.91, H25 0.09/0.11 →
  10.29/88.73/0.98, +2.3bp to 2.773%. Feeds unchanged at 14:28Z.
- Driver legs reproduce on Kalshi candles (Fed H25 0.595→0.680 on 9 Dec, 0.775/0.805/
  0.79 on 15 Dec, 0.78/0.79 on 16 Dec, 0.665→0.735→0.72/0.74; BoC H25 0.265→0.11).
- Scores: Fed drivers 8.25, market 8.33, economist 7.5, consensus 8.04, composite
  8.14 (strong hike lean); BoC drivers 1.5, market 0.71, economist 0.0, composite
  0.98 (hold). 6 Fed cards / 4 BoC; SEP merge and PCE addition legitimate.
- Consensus: Reuters factbox (22 Dec, via Yahoo) most see two more hikes, most from
  January; mpamag (21 Dec) Oxford Economics + Desjardins hold 2.75% through 2027.
- Calendar: BoC SoD today 13:30 ET; BLS Jan 8 payrolls / Jan 13 CPI 08:30 ET; FOMC
  Jan 26–27; BoC Jan 27. Freshness: as_of 09:12:46 ET vs 09:36 review → 23 minutes.

No escalation: neither prior round (12-18, 12-21) carried a major on any field.
