# Independent PM Review — General Theme Tracker (2026-12-30, 2026-W52, Round-1 Rework)

- **Verdict:** `APPROVED`
- **Candidate SHA-256:** `38441c7f5542ccd821876fb37cb4a598d82a717935f687ff9c9e2f40c99a28fe` (byte-identical to `candidate.sha256` and `evidence/handoff.md`; `structural-flags.json` = `[]`)
- **Supersedes:** round-1 `REVISE` on `73415f795b7852f3118d1a606f689519bb1527d60331c7b27eafcad056018d93` (archived in `evidence/pm-review-round1.json`)
- **Reviewer:** `reviewer-profile-gemini-helium` (separate `reviewer` profile, fresh session; **policy disclosure:** task prompt expected `gemini-4-neon`, runtime banner reports `gemini-helium` — verify model-separation policy before publishing)
- **Operator:** `gemini-helium-writer`
- **Snapshot / Cutoff:** `2026-12-30` / `2026-12-30T21:00:00Z` (~5.3h old at review; `news_as_of_utc` `2026-12-31T01:12:55Z`; `publish.py --check --week 2026-W52` and `npm run validate` exit 0; clean worktree with only `data/*/2026-W52` and `review/2026-12-30/`)

## Round-1 Blocker Closure

- **CLOSED (`oil-war-premium.events[2]`, `chain[2]`, `body_text`):** Only `theme_oil_war_premium.yaml` was modified since round 1 (mtime `21:20:12` vs `20:12:55` for the other six themes). `events[2].title`, `chain[2].label`/`detail`, and `body_text` now state that Dec 29 Brent (`$89.37`, `-0.87%`) and WTI (`$78.93`, `-1.20%`) settled **before** the late Houthi claims of attacks on Saudi facilities (~19:30–19:40 UTC settlement vs ~20:41 UTC claim, corroborated live by Gold Dollar Daily, Admiral Markets, Finance Daily US, and AInvest). `events[2].type` is now `macro`, and `events[2].source` attributes both Yahoo `BZ=F`/`CL=F` closes and the CNBC Dec 30 report. No regressions introduced (`body_text` 195w, `chain[2].label` 6w, `chain[2].detail` 25w).

## Checks

| Check | Result | Notes |
| --- | --- | --- |
| `excess_math` | pass | Recomputed from `evidence/raw/*.json` and `evidence/closes.json`: 21 returns (max err `4.9e-5` pp), 21 excess spreads (max err `4.9e-5` pp), 559 series points (max err `5.0e-5`), 30 event return pairs (max err `4.8e-5` pp), 7 proxy closes (exact `0.00000` diff), 7 20-session volume ratios (QQQ `0.69497` / `0.695` rounds to `0.70x`), 9 market-strip entries (`BZ=F` `$87.03` `-2.62%`, `CL=F` `$76.36` `-3.26%`), and all prose spot-check moves verified. |
| `timing_source` | pass | Round-1 chronology blocker resolved. All 30 events carry UTC timestamp, source, `https://` URL, `proxy_ret`, `benchmark_ret`, and `return_window`. Live web checks confirm Dec 30 Brent/WTI & EIA `+5.0M` to `428.3M` bbl, Dec 29 settlement vs Houthi claim timing, Dec 8–9 FOMC minutes quotes, SPX `7,331.44` (`-0.84%`), spot gold `$3,528.97` / low `$3,513.48`, Google Gemini 4 Hydrogen/Carbon Dec 24–25 breach, and Dec 30 cyber closes (`CIBR +3.03%`, `CRWD +3.41%`, `PANW +3.00%`, `FTNT +3.27%`). |
| `freshness` | pass | `as_of_utc` `2026-12-30T21:00:00Z` (~5.3h old, well under 48h ideal / 7d hard gate); all `depends_on` dates strictly future (`>= 2027-01-01`). |
| `readability` | pass | `summary` 77–96w (<=100), `body_text` 156–195w (<=200), `body+explainer` 281–340w (<=500), `chain` 3–5 steps (`when` <=6c, `label` <=9w, `detail` <=25w). Zero non-English strings. |
| `theme_noise` | pass | Scores match true-flag counts (`4, 3, 4, 5, 4, 4, 4`); all 6 `Continuing` themes `>= 4`; `ca-bank-earnings-momentum` appropriately `Dead` (`score=3`). |
| `proxy_tradability` | pass | All 7 proxies (`QQQ`, `ZEB.TO`, `IBIT`, `CIBR`, `GLD`, `XLE`, `TLT`) are liquid ETFs with fee, volume/ratio, `why_represents`, `tracking_gap`, and issuer URL. |

## Minor Findings (`next_cycle`, non-blocking)

1. `gold-war-premium-unwind.events[1].title`: `"headline PCE held at 3.8%"` vs revised October `3.9%` in `evidence/sources/cnbc_pce_1223.txt`.
2. `oil-war-premium.events[1..3].event_time_utc`: `21:00:00Z` equity close stamps vs `10:30 a.m. ET` EIA releases (`events[1]`, `[3]`) and ~`19:30–19:40 UTC` crude settlement / `~20:41 UTC` Houthi claim (`events[2]`).
3. `oil-war-premium.summary`: `"Houthi attacks on Saudi energy sites failed to lift prices"` conflates confirmed Dec 22 attacks (which lifted crude) with unverified late Dec 29 claimed attacks shrugged off on Dec 30.
4. `gold-war-premium-unwind.summary`: `"more than 37% below its January record"` echoes CNBC verbatim; spot close `$3,528.97` is `-36.92%` vs intraday low `$3,513.48` at `-37.20%`.
5. `us-rates-repricing.depends_on[0..1]`: `if_bull`/`if_bear` reflect rising-yield thesis rather than TLT asset outcome (inconsistent with `gold-war-premium-unwind`).
6. `gold-war-premium-unwind.chain[2].detail` & `oil-war-premium.chain[3].detail`: S&P 500 daily returns (`-0.34%`, `-0.84%`) verified in `closes.json` but absent from same theme's `body_text`/`events` (`oil chain[2]` no longer cites S&P 500).
7. `crypto-quantum-unwind.explainer`: BTC `$51,374` (`+6.96%`) derives from Yahoo `meta.regularMarketPrice` at `2026-12-31T01:02:27Z` (`8:02 p.m. ET` Dec 30); timing mismatch vs IBIT close is already disclosed.
8. `ai-capex-supercycle.events[2].url` (`chipdispatch.com` 403) & `ca-bank-earnings-momentum.events[2].url` (raw Yahoo JSON API URL).
9. `evidence/sources/fed_fomccalendars.txt`: truncated at 16,002 bytes before the 2027 table (`evidence/handoff.md` is now present and matches the new SHA).

## Flags Dispositioned

`structural-flags.json` is empty (`[]`); zero machine flags to disposition.
