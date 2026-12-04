# Rates Decisions PM review — 2026-12-04

Verdict: **REVISE** — candidate `1dc877e76e7aa742c68ce2d5380985281ec9ebd6158e6e1e9274dbb6681638ce` (operator `rates-decisions-writer`, reviewer `independent-pm`).

## Six checks

| Check | Result | Note |
|---|---|---|
| official_policy | pass | Fed held 3.75-4.00% on 28 Oct (Cook, Hammack +25bp), next 8-9 Dec with SEP; BoC +25bp to 2.50% on 28 Oct, next 9 Dec 09:45 ET. |
| pricing | pass | Kalshi five-leg mids reproduce exactly at 09:31 ET; Polymarket drifted <1pp after its frozen prints; BlueGamma SOFR 96/4 +24bp and CORRA 80/20 +20bp as of 04 Dec match the notes. |
| drivers | fail | `boc-h6` reports employment +47,000; StatCan reports total employment +24,000 (+0.1%) with +47,000 full-time only. |
| market_validation | pass | No weight >=5, so no numeric validation is owed; venue disclosures are honest and not averaged. |
| freshness | pass | 24 minutes from 09:09:24 ET snapshot to review. |
| decision_usefulness | pass | All titles <=12 words and summaries <=22 words; one summary repeats a data number (minor). |

## Findings

1. **major / must_fix — `drivers.boc.hawkish[3].data.actual`.** Title, data.actual and notes say November employment +47,000 (+0.3%). StatCan's LFS says total employment +24,000 (+0.1%); +47,000 is full-time employment and part-time fell 23,000. The card overstates the headline by 23,000 and contradicts its own part-time detail. Rebuild the card with +24,000 total, +47,000 full-time, -23,000 part-time, then re-freeze and re-review.
   - Evidence: https://www150.statcan.gc.ca/n1/daily-quotidien/261204/dq261204a-eng.htm — "Employment edged up in November (+24,000; +0.1%)... full-time employment rose by 47,000 (+0.3%) while part-time employment edged down (-23,000; -0.6%)."
2. **minor / next_cycle — `betting.fed[0].probabilities`.** Polymarket Fed 98.00/2.00/0.00 at 14:05:48Z -> 98.25/1.55/0.20 at 14:25Z. Later venue timestamp, <1pp per bucket; post-snapshot repricing.
3. **minor / next_cycle — `betting.boc[0].probabilities`.** Polymarket BoC 93.0/7.0/0.0 at 14:03:48Z -> 93.6/6.5/0.1 at 14:25Z. Same treatment.
4. **minor / next_cycle — `drivers.fed.dovish[0].summary`.** "78,000" repeats data.delta_label; §4 wants the summary to carry the policy implication only.
5. **minor / next_cycle — `drivers.fed.hawkish[2].source_url`.** ISM label/link still only covers the ISM half of a card whose data.actual also carries BEA Q3 GDP +4.3%; link BEA beside the GDP clause next cycle.

## Disposition

- Hash chain: candidate bytes == candidate.sha256; canonical(data/current.json) == candidate bytes; `publish.py --check` valid, no structural flags; worktree clean; operator stage `6af67c4` on origin/main.
- Structural flags: `[]`, so `flags_dispositioned` is empty.
- Prior rounds: 2026-12-02 and 2026-11-30 both APPROVED with minors only; no field is on a third consecutive major, so no escalation.
- No publication: `dates.json` latest remains 2026-12-02 until a corrected candidate is re-frozen and approved.
