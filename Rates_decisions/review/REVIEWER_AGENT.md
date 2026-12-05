# REVIEWER_AGENT.md — Rates Decisions annex (thin)

> Shared doctrine: [`scripts/review/REVIEWER_AGENT.md`](../../scripts/review/REVIEWER_AGENT.md)
> (roles, evidence, severity — identical for all trackers). This file only
> declares what is Rates-specific. On conflict, the shared file wins for
> mechanics; this annex wins for Rates judgment.

## Rates checks (passed to the validator as `--checks`)

`official_policy` `pricing` `drivers` `market_validation` `freshness`
`decision_usefulness` — all must be `pass` for `APPROVED` (unless PM review is skipped upon explicit user confirmation recorded in `user-override.json` per `scripts/review/REVIEWER_AGENT.md` §2).

## Rates scoring & conciseness rubric (binding)

See `Rates_decisions/AGENT.md` §3.3b–3.5: weight 1–10 integer, `weight_breakdown`
parts sum to weight, hawkish `+1` / dovish `-1`, age decay
`≤7d ×1.0 / 8–14d ×0.75 / 15–30d ×0.5 / >30d ×0.25`, same-URL split needs
distinct `facet`, weight ≥5 needs numeric market validation. Verify `consensus.{fed,boc}`
poll counts/rates against cited sources, verify scheduled macro releases populate
verified `data.forecast` & `surprise` rather than defaulting to `unverified`/`0`,
and confirm `consensus_score` (`65%` market / `35%` economist) and `composite_total`
(`50%` drivers / `50%` consensus) match `publish.py`. For `decision_usefulness`,
also verify `Rates_decisions/AGENT.md` §4 (`title` ≤ 12 words, `summary` 1 sentence
≤ 22 words without repeating `title`/`data` numbers).

## Rates source rule (binding)

Claiming StatCan / BLS / BEA / Fed / BoC requires linking that primary domain;
`via X` retellings must be labeled and down-weighted. Machine flags every
mismatch; the reviewer decides the severity.
