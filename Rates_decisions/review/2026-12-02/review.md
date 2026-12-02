# Rates Decisions — independent PM review, 2026-12-02

Verdict: **APPROVED** (candidate `1648f36f…`, snapshot 2026-12-02, reviewed 09:36 ET)

## Six checks

| Check | Result | Basis |
|---|---|---|
| official_policy | pass | Fed held 3-3/4–4% on 28 Oct (Cook, Hammack +25bp); next 8-9 Dec with SEP. BoC +25bp to 2.50% on 28 Oct, next 9 Dec 09:45 ET |
| pricing | pass | Kalshi five-leg mids reproduced at 09:26 ET: Fed 0.0050/0.9350/0.0150/0.0050/0.0450 → 97.51/1.49/1.00; BoC 0.0050/0.8950/0.1050/0.0050/0.0050 → 88.67/10.34/0.99 |
| drivers | pass | 4 Fed / 5 BoC cards, no duplicate signals, weights and facets valid, no weight ≥5 |
| market_validation | pass | Polymarket 98.4/1.45/0.15 and 90.4/9.5/0.1; BlueGamma 100% Fed (+25bp from 3.88) and 94/6 BoC (+23bp) match the notes |
| freshness | pass | as_of 09:12:15 ET, 24 minutes before review |
| decision_usefulness | pass | Titles ≤ 12 words, summaries ≤ 22 words, no duplicated numbers; gauge and market leader agree |

## Verified numbers

- Fed: BEA October PCE core +0.3% m/m / 3.3% y/y, headline +0.3% / 3.8%; Q3 GDP second estimate +4.3% (advance +3.4), private-domestic final sales +5.8%; October payrolls +165k, unemployment 4.1%, September revised to +60k; JOLTS 7.7M; ADP November +76k (October revised to +67k); ISM November 55.4 / new orders 56.9 / prices 70.2.
- BoC: StatCan October CPI 3.1% y/y, ex-energy 2.0%; LFS −4,700, unemployment 6.7%, wages +2.2%; Q3 GDP +0.5% q/q, Q2 revised from 0.8% to 1.0%.
- Calendar: BLS 4 Dec 08:30 ET Employment Situation, 10 Dec 08:30 ET CPI; StatCan October LFS page confirms next LFS on 4 Dec 2026.
- Scoring recomputed: Fed 10 base / 9.5 effective / strong hike lean; BoC 4 base / 2.25 effective / lean hike; mean |weight| 2.5 and 2.0.

## Findings (all minor, next_cycle)

1. `drivers.fed.hawkish[2].source_url` — the JOLTS link does not carry the +165k payrolls or +76k ADP figures; the payrolls release has no link in the card.
2. `drivers.fed.hawkish[2].observed_at` — carried October payrolls evidence moved from 2026-11-06 to 2026-12-02 when JOLTS/ADP were folded in; the 8.0 → 9.5 effective move should be auditable via an explicit vintage note.
3. `drivers.fed.hawkish[3].source` — card labelled ISM but leads with BEA GDP figures; the BEA link sits only in reason.

No critical or major findings. Prior-round minors (BoC reproduction, BlueGamma CORRA sentence, ladder move) are all cleared this round. Escalation not triggered: the two prior reviews carry no repeated major on any field.
