# PM review — Rates Decisions 2026-12-16

- Verdict: **APPROVED**
- Candidate SHA-256: `12942c8e2317a466bbf5d846cf6a4d859bcf1436e32ed827c7d0990f4b12cab0`
- Reviewer: independent-pm · Operator: rates-decisions-writer
- Reviewed at: 2026-12-16T09:33:00-05:00

## Checks
official_policy pass · pricing pass · drivers pass · market_validation pass · freshness pass · decision_usefulness pass

## Evidence highlights
- Hash/sidecar/current.json match; structural-flags.json = []; worktree clean; publish --check valid.
- Fed Dec 9: +25bp to 4.00-4.25%, 12-0, ample reserves, "timely return" to 2%; SEP 2027 median 4.6 (from 4.1), core PCE 2027 2.7, PCE 2.4, 2026 4.1/3.3/3.7, 2028 core 2.3.
- BoC Dec 9: +25bp to 2.75% (Bank Rate 3.00%, deposit 2.70%); 2.2% Q3, 2.4% first three quarters after revisions, less slack, Q4 tariff drag; next decision Jan 27 2027 with MPR.
- Williams Dec 15 speech (newyorkfed.org): further tightening likely appropriate next year; 2% inflation in 2029.
- Census Nov retail sales (Dec 16 PDF): 0.0% m/m, +6.2% y/y, Oct revised up to 0.3%, gasoline -5.3%, ex-auto&gas +0.7%.
- Nov PPI: 5.7% y/y, ex-food-energy-trade +0.4% m/m / 4.9% y/y (third-party carriers; bls.gov blocks bots).
- Pricing: Kalshi Fed 79.60/19.40/1.00 and BoC 16.41/82.56/1.03 reproduce at the frozen 09:16:07 ET stamp; Polymarket matches to 0.05pp; BlueGamma SOFR 66%/+17bp/3.88% and CORRA 15%/+4bp/2.50% (candidate's 16% is 1pp off, minor).
- Scores: Fed drivers +10, market 7.41, economist 7.5, consensus 7.44, composite 8.72, strong hike lean; BoC 2, 1.22, 0.0, 0.79, 1.40, hold.
- Calendar: Philly Fed Dec 17 13:30 UTC forecast 12.0 / prev 6.3 (link 404, minor); BEA Dec 23 08:30 PIO Nov 2026; FOMC Jan 27; BoC Jan 27.

## Findings
1. minor — meetings.boc.pricing.note, notes: BlueGamma CORRA 15/85 not 16/84; gap 1.4pp not 0.4pp (next_cycle).
2. minor — calendar[0].source_url: Philadelphia Fed MBOS URL 404s (next_cycle).
3. minor — notes: PPI "in line with consensus" is slightly loose (5.7 vs 5.8-5.9 expected) (next_cycle).
4. fixed — drivers.fed.dovish[0].market_validation: prior major's Kalshi path dates corrected and verified.
5. fixed — prior minors: BoC bond leg primary valet, core measures separated, forecast trimmed, Fed path dates corrected.

No escalation. No structural flags.
