# Independent PM Review — General Theme Tracker (`2027-01-01` / `2026-W53`)

- **Verdict:** `APPROVED`
- **Candidate SHA-256:** `6bbd0690f7c4298455102088b652154c78bbaccbf41948a381917e650ab085b2` (matches `candidate.sha256` and `evidence/logs_freeze.txt`)
- **Structural flags:** `0` (`structural-flags.json` = `[]`)
- **Operator:** `gemini-helium-writer`
- **Reviewer:** `reviewer-profile-gemini-helium`
- **Reviewed at:** `2027-01-01T21:03:03-05:00`

## Policy & Process Disclosures

1. **Reviewer model identity:** The task prompt expected `gemini-4-neon`, but this cron session ran under `gemini-helium` inside the separate `reviewer` profile and fresh session. Signed honestly as `reviewer-profile-gemini-helium` so model-separation policy can be verified by the user before publishing.
2. **Missing `evidence/handoff.md`:** `2027-01-01/evidence/` contains all raw responses, `closes.json`, `numbers.json`, manifests, scripts, and freeze/validate logs, but no `handoff.md`. SHA verification was performed against `candidate.sha256` and `evidence/logs_freeze.txt`.

## Six Checks

| Check | Result | Notes |
| --- | --- | --- |
| `excess_math` | `pass` | 42 returns (max err 0.000049pp), 21 excess spreads (max err 0.000081pp), 566 series points (max err 0.000050), 35 event pairs (max err 0.000048pp), 7 closes, 7 20-day vol ratios (+ CIBR Dec 30 1.8657x), 9 market-strip entries (Brent March roll +7.1% live-verified). |
| `timing_source` | `pass` | All 35 events have valid ISO8601 UTC timestamps, sources, `https://` URLs, and benchmarked returns; no post-cutoff events inside `events[]`; 59 unique `https://` commentary URLs. |
| `freshness` | `pass` | `as_of_utc = 2026-12-31T21:00:00Z` (29.0h old at 2027-01-01 21:00 EST, <=48h ideal; NYSE/Nasdaq/TSX closed Jan 1 for New Year's Day). Post-cutoff Jan 1 Iran strikes and BTC slide are clearly separated (`news_as_of_utc = 2027-01-02T01:00:00Z`). |
| `readability` | `pass` | Summaries 78–99 words (<=100); bodies 156–184 words (<=200); body+explainer 303–356 words (<=500); chains 3–5 steps (`when <= 6` chars, `label <= 9` words, `detail <= 21` words); zero CJK characters. |
| `theme_noise` | `pass` | `score == true_count` on all 7 themes; all 6 `Continuing` themes score 4–5 (>=3); `ca-bank-earnings-momentum` is `Dead` (score 3). `cyber` dropped 5→4 (`volume_confirm=false`, 1.04x); `us-rates` rose 4→5 (`volume_confirm=true`, 1.78x). |
| `proxy_tradability` | `pass` | 1 liquid ETF per theme (`QQQ`, `ZEB.TO`, `IBIT`, `CIBR`, `GLD`, `XLE`, `TLT`) with fee, liquidity note, tracking gap, rationale, and issuer URL. |

## Minor Findings (`next_cycle`, non-blocking)

1. **`ai-capex-supercycle` (`body_text`, `chain[1]`, `events[3].title`):** Conflates Trump's Dec 27 announcement not to sign/veto S. 6088 with constitutional enactment on Jan 1 (`summary`, `explainer`, and `chain[4]` accurately say around Jan 1; `events[3]` return window Dec 24→Dec 28 is accurate).
2. **`evidence/handoff.md`:** Missing standalone handoff memo.
3. **`cyber-ai-defense-spend` (`summary`, `body_text`, `events[4].title`):** Datadog `"dropped about 4%"` reflects intraday/midday reporting (CNBC/Reuters); Yahoo Finance post-close reports DDOG closed `-1.69%`.
4. **`market_snapshot.regime` / `themes`:** White House Dec 30 15% refined copper tariff (`HG=F` +10.11%, `FCX` +12.5%) is in `commentary/2026-W53.yaml` but absent from the 7 theme slots (watch candidate next cycle).
5. **`us-rates-repricing` (`depends_on[0..2]`):** Carried-over `if_bull`/`if_bear` polarity uses rising-yield thesis outcomes rather than `TLT` asset outcomes.
6. **Source hygiene:** `chipdispatch.com` (HTTP 403 on writer fetch; prefer `clerk.house.gov` Roll Call 382) and `ndaq.com` (AI-generated market-close aggregator, used alongside Yahoo closes).
7. **`crypto-quantum-unwind` (`events[4].title`):** Dec 30 BTC-USD return `3.9663%` truncated to `3.96%` rather than rounded to `3.97%`.
8. **Catalyst order:** `depends_on` lists are non-chronological on `crypto`, `gold`, and `us-rates`.
