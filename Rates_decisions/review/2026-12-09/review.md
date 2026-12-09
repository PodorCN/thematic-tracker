# Rates Decisions — PM review 2026-12-09 (post-decision refresh)

Verdict: **APPROVED** — candidate `702c261a8db4` (15:12 ET), reviewer `independent-pm`, operator `rates-decisions-writer`.

This is the re-freeze that replaces the 09:12 pre-decision candidate `c7931b43` approved at 09:36. Different SHA, so the earlier approval is void; nothing from it carries over except that every open finding had to be re-checked against the new bytes.

## Why approved

- Hash: candidate bytes hash to `702c261a…3251b`, matching `candidate.sha256`; candidate content equals `data/current.json`; `structural-flags.json` is `[]`; `publish.py --check` reports a valid structure with no flags.
- Official policy (primary domains): Fed statement of 9 Dec 2026 released 2:00 p.m. EST raised the target range by 1/4 point "to 4 to 4-1/4 percent", "approved … by a 12-0 vote", with the statement's activity/inflation/ample-reserves language matching the candidate word for word. The December SEP table gives 2027 funds 4.6 (4.6–4.9 central), 2026 4.1, 2028 4.1, 2029 3.6, longer run 3.4; 2027 core PCE 2.7 (2028 2.3); GDP 2.9/2.5; unemployment 4.1/4.2 — all as recorded. BoC release of 9 Dec raised the overnight rate 25bp to 2.75% "with the Bank Rate at 3% and the deposit rate at 2.70%", reported 2.4% growth over the first three quarters and less slack, October CPI 3.1% (2.2% ex-gasoline, core little changed), lower energy prices improving the near-term outlook, and a Q4 slowdown as US tariffs drag exports.
- Pricing: both Kalshi January ladders reproduce exactly on the candlestick at the frozen as_of minute. Fed 15:02:12 ET: H25 0.67/0.68 (mid 0.675), H0 0.305, H26 0.025, C25 0.015, C26 0.005, raw sum 1.025 → 68.29% hike / 29.76% hold / 1.95% cut; +17.1bp to 4.30% from 4.125. BoC 15:02:45 ET: HOLD 0.63/0.68 (mid 0.655), H25 0.315, H25P 0.055, C25 0.055, C25P 0.010, raw sum 1.090 → 33.94% / 60.10% / 5.96%; +8bp to 2.83%. Both as_of stamps are after the 09:45 ET BoC and 14:00 ET Fed decisions, so the "pre-decision data passed off as post-decision" hard rule is not triggered.
- Market validation: fed-h1's candle claim reproduces — 14:00 ET 0.59/0.60 (mid 0.595) to 15:00 ET 0.67/0.69 (mid 0.680), +8.5pp, 109,202.94 contracts over 14:00–15:00 ET excluding the 13:59–14:00 candle (candidate says 109,203).
- Polymarket: recorded prints 68.92/29.49/1.60 (Fed, 19:58Z) and 30.29/67.88/1.82 (BoC, 20:02Z) are internally consistent with the raw legs quoted in the notes and sit within 0.3pp of the venue's later prints; the BoC 7.8pp hold gap versus thin Kalshi is disclosed rather than averaged.
- Drivers: seven cards, all published today, weights 4/3/2 (Fed) and 4/3/2/1 (BoC), breakdowns sum, mean |weight| 3.0 and 2.5, no weight ≥5 without validation, distinct facets on the four same-URL BoC cards. All titles ≤12 words, summaries ≤22 words and one sentence, reasons ≤60 words.
- Scores: market consensus recomputes (Fed 6.19, BoC 2.37 on the averaged venue probabilities); economist side unavailable/split, so consensus is market-only; composites recompute to 7.60 (strong hike lean) and 3.19 (lean hike).
- Freshness: freeze 15:12 ET, review 15:53 ET; pricing 10 minutes before freeze.
- Calendar: Dec 10 US CPI verified on the BLS schedule (Nov 2026 → Dec 10, 08:30 AM), Dec 14 Canadian CPI verified on StatCan (subject page states "Next release November CPI: Monday, December 14"), both January 27 2027 meetings verified on the Fed calendar (January 26-27) and the BoC statement.
- Prior findings: fed-h6 is gone with the pre-decision set; the BoC consensus block no longer cites an agency behind a Kitco link; the Polymarket drift items are superseded by today's later prints. None survives as-is.

## Minor / next cycle

- `consensus.boc.poll_summary` says the 4 Dec Reuters poll "covered only the December 9 decision", but the same article reports 15/28 seeing at least one more hike in H1 2027 and almost 40% seeing the next rise early next year. "Unavailable" is still defensible (no January-specific distribution), but the coverage sentence should be reworded.
- `meetings.boc.pricing.note` says "legs are 5c wide on 0.8k-2.5k contracts"; at the snapshot only HOLD/H25 were 5c wide (tails 1c) and per-leg volume was 223–850 contracts (event total ~2.2k).
- `notes` BlueGamma parenthetical: the Fed page now prints "Current federal funds rate 4.13%" (not 3.88%) while still showing next meeting 09 Dec 2026 / last update 08 Dec 2026; the exclusion stands but the number should be re-pulled.
- Post-snapshot repricing: Kalshi Fed H25 0.675→0.685, BoC HOLD 0.655→0.690 (hold 60.10→66.03), Polymarket <1pp; all ≤5.9pp, no direction change.
