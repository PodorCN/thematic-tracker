#!/usr/bin/env python3
"""Rates_decisions structural gate + reviewer gate + publisher.

    python3 scripts/publish.py --check   # structural check only (errors fail, flags warn)
    python3 scripts/publish.py           # full gate, then publish snapshot
    python3 scripts/publish.py --skip-review --user-confirmed "..."  # ONLY with explicit user confirmation

Flow (SHA-bound, no self-review):
  1. edit data/current.json (snapshot_date = today Toronto)
  2. python3 scripts/freeze.py         # -> review/<today>/{candidate.json, candidate.sha256, structural-flags.json}
  3. reviewer writes review/<today>/pm-review.json (see scripts/review/REVIEWER_AGENT.md)
     (or, ONLY with explicit user confirmation, pass --skip-review --user-confirmed "<note>"
      to record review/<today>/user-override.json instead of pm-review.json)
  4. python3 scripts/publish.py       # validates structure + review (or explicit user override) + sha binding, then archives

Shared reviewer mechanics (freeze bytes, SHA binding, verdict coherence) live
in scripts/review/ and are identical for all trackers. Only validate() below
(structure math) and RATES_CHECKS are product-specific.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import re
import subprocess
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from review.core import (  # noqa: E402
    MIN_USER_CONFIRMATION_LEN, canonical, sha_hex, toronto_today, write_user_override,
)
from review.flags_rates_decisions import structural_flags  # noqa: E402
from review.validate_pm_review import validate as validate_review  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"

RATES_CHECKS = [
    "official_policy", "pricing", "drivers",
    "market_validation", "freshness", "decision_usefulness",
]

TORONTO = ZoneInfo("America/Toronto")
_NAN_INF = re.compile(r"\bNaN\b|Infinity")
_HTTPS = re.compile(r"^https://")
_DATE_ONLY = re.compile(r"^\d{4}-\d{2}-\d{2}$")

# Drivers only carry across a policy decision if they are this significant;
# anything lighter that predates meetings.<bank>.last_meeting.date is pruned.
CARRY_OVER_MIN_WEIGHT = 6

VALID_ECONOMIST_CALLS = ("hike", "hold", "cut", "split", "unavailable")
PROB_HOLD_DAMPING = 0.25
MARKET_CONSENSUS_WEIGHT = 0.65
ECONOMIST_CONSENSUS_WEIGHT = 0.35
DRIVERS_COMPOSITE_WEIGHT = 0.50
CONSENSUS_COMPOSITE_WEIGHT = 0.50


def _toronto_day(value: object) -> str | None:
    if isinstance(value, str) and _DATE_ONLY.match(value.strip()):
        return value.strip()  # date-only = Toronto date as written
    try:
        moment = value if isinstance(value, dt.datetime) else dt.datetime.fromisoformat(str(value))
    except ValueError:
        return None
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=TORONTO)
    return moment.astimezone(TORONTO).strftime("%Y-%m-%d")


def _age_days(observed: object, as_of: dt.datetime) -> int:
    # Calendar-day difference in Toronto (not millisecond math).
    a, b = _toronto_day(observed), _toronto_day(as_of.isoformat())
    if not a or not b:
        return 0
    return (dt.date.fromisoformat(b) - dt.date.fromisoformat(a)).days


def _decay(days: int) -> float:
    return 1 if days <= 7 else 0.75 if days <= 14 else 0.5 if days <= 30 else 0.25


def _band_of(total: float | int) -> str:
    if total >= 7:
        return "strong hike lean"
    if total > 3:
        return "lean hike"
    if total >= -3:
        return "hold"
    if total > -7:
        return "lean cut"
    return "strong cut lean"


def _valid_probs(probs: object) -> bool:
    if not isinstance(probs, dict):
        return False
    if set(probs.keys()) != {"hike", "hold", "cut"}:
        return False
    vals = [probs["hike"], probs["hold"], probs["cut"]]
    if any(not isinstance(v, (int, float)) or isinstance(v, bool) or not math.isfinite(v) or v < 0 or v > 1
           for v in vals):
        return False
    total = sum(vals)
    return 0.99 <= total <= 1.01


def score_from_probs(probs: dict[str, float]) -> float:
    """Map a {hike, hold, cut} distribution to [-10, +10]."""
    raw = 10.0 * (probs["hike"] - probs["cut"]) * (1.0 - PROB_HOLD_DAMPING * probs["hold"])
    return round(max(-10.0, min(10.0, raw)), 2)


def compute_market_consensus_score(doc: dict, bank: str) -> float | None:
    """Average available market-implied & prediction-market distributions -> [-10, +10]."""
    venues: list[dict[str, float]] = []
    pricing = (doc.get("meetings") or {}).get(bank, {}).get("pricing") or {}
    if pricing.get("probability_status") != "unavailable" and _valid_probs(pricing.get("probabilities")):
        venues.append(pricing["probabilities"])
    for entry in (doc.get("betting") or {}).get(bank) or []:
        if entry.get("status") in ("available", "live") and _valid_probs(entry.get("probabilities")):
            venues.append(entry["probabilities"])
    if not venues:
        return None
    n = len(venues)
    avg = {
        k: sum(float(v[k]) for v in venues) / n
        for k in ("hike", "hold", "cut")
    }
    return score_from_probs(avg)


def compute_economist_consensus_score(entry: object) -> float | None:
    """Map an economist poll / calendar consensus entry -> [-10, +10]."""
    if not isinstance(entry, dict):
        return None
    poll_probs = entry.get("poll_probabilities")
    if _valid_probs(poll_probs):
        return score_from_probs(poll_probs)
    call = entry.get("economist_call")
    if call in ("hike", "cut"):
        sign = 1.0 if call == "hike" else -1.0
        share = entry.get("call_share")
        if (isinstance(share, (int, float)) and not isinstance(share, bool)
                and math.isfinite(share) and 0 < share <= 1):
            implied_hold = 1.0 - float(share)
            return round(sign * 10.0 * float(share) * (1.0 - PROB_HOLD_DAMPING * implied_hold), 2)
        # Modal forecast (e.g. calendar consensus rate without dispersion count)
        return round(sign * 7.5, 2)
    if call == "hold":
        return 0.0
    return None


def compute_consensus_scores(doc: dict, bank: str) -> dict[str, float | None]:
    mkt = compute_market_consensus_score(doc, bank)
    econ = compute_economist_consensus_score(((doc.get("consensus") or {}).get(bank)))
    if mkt is not None and econ is not None:
        cons = round(MARKET_CONSENSUS_WEIGHT * mkt + ECONOMIST_CONSENSUS_WEIGHT * econ, 2)
    else:
        cons = mkt if mkt is not None else econ
    return {
        "market_consensus_score": mkt,
        "economist_consensus_score": econ,
        "consensus_score": cons,
    }


def compute_composite_total(eff_signed: float, consensus_score: float | None) -> float:
    clamped_eff = max(-10.0, min(10.0, eff_signed))
    if consensus_score is not None:
        return round(DRIVERS_COMPOSITE_WEIGHT * clamped_eff + CONSENSUS_COMPOSITE_WEIGHT * consensus_score, 2)
    return round(clamped_eff, 2)


def driver_day(driver: dict) -> str | None:
    return _toronto_day(driver.get("published_at") or driver.get("observed_at"))


def is_stale_driver(driver: dict, last_meeting_date: object) -> bool:
    """True if the driver predates the last decision and is not significant enough to keep."""
    if not isinstance(last_meeting_date, str) or not _DATE_ONLY.match(last_meeting_date):
        return False
    weight = driver.get("weight")
    if isinstance(weight, int) and weight >= CARRY_OVER_MIN_WEIGHT:
        return False
    day = driver_day(driver)
    return bool(day) and day < last_meeting_date


def validate(doc: dict) -> list[str]:
    errors: list[str] = []

    def fail(message: str) -> None:
        errors.append(message)

    try:
        as_of = dt.datetime.fromisoformat(str(doc.get("as_of", "")))
    except ValueError:
        fail("as_of must be ISO8601 with offset")
        as_of = None

    has_consensus_block = "consensus" in doc and doc.get("consensus") is not None
    if "consensus" in doc and not isinstance(doc.get("consensus"), dict):
        fail("consensus must be an object when present")

    for bank in ("fed", "boc"):
        pricing = (doc.get("meetings", {}).get(bank, {}).get("pricing"))
        if not pricing:
            fail(f"meetings.{bank}.pricing missing")
            continue
        probs = pricing.get("probabilities")
        if probs is not None:
            vals = list((probs or {}).values())
            if len(vals) != 3:
                fail(f"{bank}: probabilities must have exactly 3 keys (hike/hold/cut)")
            total = sum(vals)
            if any(not isinstance(v, (int, float)) or not math.isfinite(v) or v < 0 or v > 1
                   for v in vals):
                fail(f"{bank}: probability out of [0,1]")
            if total < 0.99 or total > 1.01:
                fail(f"{bank}: probabilities sum {total:.3f}, must be 0.99-1.01")
        elif pricing.get("probability_status") != "unavailable":
            fail(f'{bank}: null probabilities require probability_status "unavailable"')
        if not _HTTPS.match(str(pricing.get("source_url") or "")):
            fail(f"meetings.{bank}.pricing.source_url must be https://")

        for entry in (doc.get("betting", {}).get(bank) or []):
            if entry.get("status") == "available" and entry.get("probabilities"):
                subtotal = sum(entry["probabilities"].values())
                if subtotal < 0.99 or subtotal > 1.01:
                    fail(f"betting.{bank}.{entry.get('platform')}: "
                         f"probabilities sum {subtotal:.3f}")

        if has_consensus_block:
            c_entry = (doc.get("consensus") or {}).get(bank)
            if not isinstance(c_entry, dict):
                fail(f"consensus.{bank} missing")
            else:
                ecall = c_entry.get("economist_call")
                if ecall not in VALID_ECONOMIST_CALLS:
                    fail(f"consensus.{bank}.economist_call must be one of {VALID_ECONOMIST_CALLS}")
                if ecall != "unavailable" and not _HTTPS.match(str(c_entry.get("source_url") or "")):
                    fail(f"consensus.{bank}.source_url must be https://")
                pp = c_entry.get("poll_probabilities")
                if pp is not None and not _valid_probs(pp):
                    fail(f"consensus.{bank}.poll_probabilities must have hike/hold/cut summing to 0.99-1.01")
                share = c_entry.get("call_share")
                if share is not None and (
                    not isinstance(share, (int, float)) or isinstance(share, bool)
                    or not math.isfinite(share) or share <= 0 or share > 1
                ):
                    fail(f"consensus.{bank}.call_share must be in (0, 1]")

        drivers = doc.get("drivers", {}).get(bank)
        if not drivers:
            fail(f"drivers.{bank} missing")
            continue
        ordered: list[dict] = []
        for side, want in (("hawkish", 1), ("dovish", -1)):
            for driver in drivers.get(side) or []:
                ordered.append(driver)
                if driver.get("direction") != want:
                    sign = "+1" if want > 0 else "-1"
                    fail(f"{bank}/{driver.get('id')}: in \"{side}\" array but "
                         f"direction={driver.get('direction')} (must be {sign})")
        last_meeting_date = (doc.get("meetings", {}).get(bank, {})
                             .get("last_meeting", {}).get("date"))
        seen: set[str] = set()
        signed = w_sum = eff_signed = 0
        for driver in ordered:
            did = driver.get("id")
            if not did or did in seen:
                fail(f'{bank}: duplicate or missing driver id "{did}"')
            seen.add(did)
            weight = driver.get("weight")
            if not isinstance(weight, int) or weight < 1 or weight > 10:
                fail(f"{bank}/{did}: weight must be integer 1-10")
                continue
            wb = driver.get("weight_breakdown") or {}
            parts = [wb.get("deviation"), wb.get("importance"), wb.get("surprise")]
            try:
                numbers = [float(p) for p in parts]
            except (TypeError, ValueError):
                numbers = []
            if len(numbers) != 3 or any(not math.isfinite(n) for n in numbers):
                fail(f"{bank}/{did}: weight_breakdown needs deviation+importance+surprise numbers")
            elif abs(sum(numbers) - weight) > 1e-9 or wb.get("total") != weight:
                plus = "+".join(str(wb.get(k)) for k in ("deviation", "importance", "surprise"))
                fail(f"{bank}/{did}: breakdown ({plus}) must sum to weight {weight} "
                     f"(and total={weight})")
            if is_stale_driver(driver, last_meeting_date):
                fail(f"{bank}/{did}: published {driver_day(driver)}, before last decision "
                     f"{last_meeting_date}, weight {weight} — prune it "
                     f"(only weight ≥{CARRY_OVER_MIN_WEIGHT} carries across a decision; "
                     "npm run prune)")
            if not _HTTPS.match(str(driver.get("source_url") or "")):
                fail(f"{bank}/{did}: source_url must be https://")
            if weight >= 7 and driver.get("market_validation") in (None, "unverified"):
                fail(f"{bank}/{did}: weight ≥7 requires market validation evidence")
            try:
                dt.datetime.fromisoformat(str(driver.get("observed_at", "")))
            except ValueError:
                fail(f"{bank}/{did}: observed_at must be ISO8601")
            direction = driver.get("direction") if driver.get("direction") in (1, -1) else 0
            signed += direction * weight
            w_sum += abs(weight)
            if as_of is not None:
                eff_signed += direction * weight * _decay(_age_days(driver.get("observed_at"), as_of))
        if ordered and w_sum / len(ordered) > 5:
            fail(f"{bank}: mean |weight| {w_sum / len(ordered):.1f} > 5 → score inflation")
        score_obj = doc.get("total_score", {}).get(bank, {})
        declared = score_obj.get("base_total")
        recomputed = max(-10, min(10, signed))
        if declared != recomputed:
            fail(f"{bank}: total_score.base_total={declared} but drivers sum to {recomputed}")
        declared_eff = score_obj.get("effective_total")
        eff_rounded = round(eff_signed, 2)
        if (not isinstance(declared_eff, (int, float))
                or abs(declared_eff - eff_rounded) > 0.06):
            fail(f"{bank}: total_score.effective_total={declared_eff} but age-decayed "
                 f"recompute is {eff_rounded:.2f} "
                 "(decay ≤7d×1 / 8–14d×0.75 / 15–30d×0.5 / >30d×0.25 vs as_of)")

        uses_composite = has_consensus_block or "composite_total" in score_obj or "consensus_score" in score_obj
        if uses_composite:
            c_scores = compute_consensus_scores(doc, bank)
            for key in ("market_consensus_score", "economist_consensus_score", "consensus_score"):
                expected_c = c_scores[key]
                declared_c = score_obj.get(key)
                if expected_c is None:
                    if declared_c is not None:
                        fail(f"{bank}: total_score.{key}={declared_c} but expected null")
                elif not isinstance(declared_c, (int, float)) or isinstance(declared_c, bool) or abs(declared_c - expected_c) > 0.06:
                    fail(f"{bank}: total_score.{key}={declared_c} but recompute is {expected_c:.2f}")
            expected_comp = compute_composite_total(eff_rounded, c_scores["consensus_score"])
            declared_comp = score_obj.get("composite_total")
            if (not isinstance(declared_comp, (int, float)) or isinstance(declared_comp, bool)
                    or abs(declared_comp - expected_comp) > 0.06):
                fail(f"{bank}: total_score.composite_total={declared_comp} but recompute is {expected_comp:.2f}")
            declared_drv_band = score_obj.get("driver_band")
            if declared_drv_band is not None:
                exp_drv_band = _band_of(eff_rounded)
                if str(declared_drv_band).lower() != exp_drv_band:
                    fail(f'{bank}: driver_band "{declared_drv_band}" does not match effective_total {eff_rounded} '
                         f'(expected "{exp_drv_band}")')
            declared_band = str(score_obj.get("band") or "")
            expected_band = _band_of(expected_comp)
            if declared_band.lower() != expected_band:
                fail(f'{bank}: band "{declared_band}" does not match composite_total {expected_comp} '
                     f'(expected "{expected_band}")')
        else:
            declared_band = str(score_obj.get("band") or "")
            expected_first = _band_of(recomputed).split(" ")[0].lower()
            hold_ok = recomputed >= -3 and recomputed <= 3 and declared_band.lower() == "hold"
            if expected_first not in declared_band.lower() and not hold_ok:
                fail(f'{bank}: band "{declared_band}" does not match base_total {recomputed} '
                     f'(expected ~"{_band_of(recomputed)}")')

    all_ids = [
        d.get("id")
        for bank in ("fed", "boc")
        for side in ("hawkish", "dovish")
        for d in (doc.get("drivers", {}).get(bank, {}).get(side) or [])
    ]
    if len(set(all_ids)) != len(all_ids):
        fail("duplicate driver id across fed/boc")

    for event in doc.get("calendar") or []:
        if not event.get("date_toronto"):
            fail(f"calendar \"{event.get('event')}\": date_toronto required")
        if event.get("date_only"):
            if event.get("datetime_toronto") or event.get("datetime_utc"):
                fail(f"calendar \"{event.get('event')}\": date_only events must set datetimes to null")
        elif not event.get("datetime_toronto") or not event.get("datetime_utc"):
            fail(f"calendar \"{event.get('event')}\": timed releases require "
                 "datetime_toronto + datetime_utc")
        if not _HTTPS.match(str(event.get("source_url") or "")):
            fail(f"calendar \"{event.get('event')}\": source_url must be https://")
    return errors


def _frontend_dirty() -> list[str] | None:
    watched = ["Rates_decisions/index.html", "Rates_decisions/app.js",
               "Rates_decisions/styles.css", "Rates_decisions/dev-server.js",
               "Rates_decisions/scripts/"]
    try:
        out = subprocess.run(
            ["git", "diff", "--name-only"], cwd=ROOT.parent,
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True,
        ).stdout + subprocess.run(
            ["git", "diff", "--cached", "--name-only"], cwd=ROOT.parent,
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True,
        ).stdout
    except (OSError, subprocess.SubprocessError):
        return None
    files = [line.strip() for line in out.splitlines() if line.strip()]
    return [f for f in files if any(f == w or f.startswith(w) for w in watched)]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true",
                        help="structural check only (errors fail, flags warn)")
    parser.add_argument("--skip-review", action="store_true",
                        help="skip independent PM review gate ONLY with explicit user confirmation")
    parser.add_argument("--user-confirmed", default=None, metavar="NOTE",
                        help="non-empty confirmation note recording the user's explicit instruction (>= 8 chars)")
    args = parser.parse_args(argv)

    note = str(args.user_confirmed or "").strip()
    if args.skip_review and not note:
        print('✗ --skip-review requires --user-confirmed "<note>" recording the user\'s explicit confirmation.')
        return 1
    if args.user_confirmed is not None and not args.skip_review:
        print("✗ --user-confirmed may only be passed together with --skip-review.")
        return 1

    current_path = DATA_DIR / "current.json"
    try:
        raw = current_path.read_text(encoding="utf-8")
    except OSError as exc:
        print(f"✗ current.json unreadable: {exc}")
        return 1
    if _NAN_INF.search(raw):
        print("✗ structural validation failed:\n  - JSON contains NaN/Infinity")
        return 1
    try:
        doc = json.loads(raw)
    except ValueError as exc:
        print(f"✗ current.json is not valid JSON: {exc}")
        return 1

    errors = validate(doc)
    flags = structural_flags(doc) if isinstance(doc, dict) else []
    if errors:
        print("✗ structural validation failed:")
        for error in errors:
            print(f"  - {error}")
        return 1
    print("✓ structure valid")
    if flags:
        print(f"! {len(flags)} structural flag(s) need reviewer disposition:")
        for flag in flags:
            print(f"  ! [{flag['code']}] {flag['field']}: {flag['message']}")
    else:
        print("✓ no structural flags")
    if args.check:
        return 0

    today = toronto_today()
    if doc.get("snapshot_date") != today:
        print(f"✗ snapshot_date is {doc.get('snapshot_date') or '(missing)'} "
              f"but today (Toronto) is {today}.")
        print("  Set it, re-run freeze (which voids prior review), then publish.")
        return 1

    review_dir = ROOT / "review" / today
    cand_path = review_dir / "candidate.json"
    sha_path = review_dir / "candidate.sha256"
    pm_path = review_dir / "pm-review.json"
    flags_path = review_dir / "structural-flags.json"
    required = (cand_path, sha_path, flags_path) if args.skip_review else (cand_path, sha_path, pm_path, flags_path)
    missing = [p for p in required if not p.exists()]
    if missing:
        print("✗ reviewer gate: frozen review bundle incomplete.")
        for path in missing:
            print(f"  - missing {path.relative_to(ROOT)}")
        if (ROOT / "review" / f"{today}.md").exists():
            print(f"  NOTE: legacy review/{today}.md exists but is NO LONGER accepted "
                  "(no SHA binding, self-review). Run: python3 scripts/freeze.py")
        print("  Flow: python3 scripts/freeze.py -> reviewer writes pm-review.json "
              "(see scripts/review/REVIEWER_AGENT.md) -> python3 scripts/publish.py")
        return 1

    cand_bytes = cand_path.read_bytes()
    filed_sha = sha_path.read_text(encoding="utf-8").strip()
    if sha_hex(cand_bytes) != filed_sha:
        print("✗ candidate.sha256 does not match candidate.json bytes — candidate was "
              "edited after freezing. Re-freeze.")
        return 1
    if sha_hex(canonical(doc)) != filed_sha:
        print("✗ data/current.json differs from frozen candidate (canonical sha mismatch).")
        print("  Any edit after freeze voids the review — re-run freeze with --force and re-review.")
        return 1

    if not args.skip_review:
        problems = validate_review(cand_path, pm_path, flags_path, RATES_CHECKS, True)
        if problems:
            print("✗ reviewer gate: pm-review validation failed:")
            for problem in problems:
                print(f"  - {problem}")
            return 1
        print("✓ pm-review valid (APPROVED, sha "
              f"{json.loads(pm_path.read_text(encoding='utf-8')).get('candidate_sha256', '')[:12]}…)")
        disp = json.loads(pm_path.read_text(encoding="utf-8")).get("flags_dispositioned") or []
        uncovered = [fl for fl in flags
                     if not any(d.get("code") == fl["code"] and d.get("field") == fl["field"] for d in disp)]
        if uncovered:
            print("✗ reviewer gate: current data has flags the review does not disposition:")
            for flag in uncovered:
                print(f"  - [{flag['code']}] {flag['field']}")
            return 1

    dirty = _frontend_dirty()
    if dirty is None:
        print("  ! git check skipped (not a git repo?) — ensure no frontend changes ride along")
    elif dirty:
        print("✗ data/frontend separation: frontend or scripts changed in working tree:")
        for path in dirty:
            print(f"  - {path}")
        print("  Ship frontend in an independent PR; data publish must be data-only.")
        return 1

    if args.skip_review:
        try:
            override_path = write_user_override(review_dir, today, filed_sha, note, flags)
        except ValueError as exc:
            print(f"✗ user confirmation invalid: {exc}")
            return 1
        print(f"⚠ reviewer gate skipped by explicit user confirmation -> {override_path.relative_to(ROOT)}")

    archive_path = DATA_DIR / "archive" / f"{today}.json"
    archive_path.parent.mkdir(parents=True, exist_ok=True)
    archive_path.write_bytes(cand_bytes)
    (DATA_DIR / "latest.json").write_bytes(cand_bytes)
    dates_path = DATA_DIR / "dates.json"
    dates = {"latest": today, "dates": []}
    if dates_path.exists():
        dates = json.loads(dates_path.read_text(encoding="utf-8"))
    dates["latest"] = today
    dates["dates"] = sorted(set([today, *(dates.get("dates") or [])]), reverse=True)
    for day in dates["dates"]:
        if not (DATA_DIR / "archive" / f"{day}.json").exists():
            print(f"  ! dates.json lists {day} but archive/{day}.json is missing")
    dates_path.write_text(json.dumps(dates, indent=2) + "\n", encoding="utf-8")
    status = "user-confirmed override" if args.skip_review else "reviewed candidate"
    print(f"✓ published snapshot {today} (bytes == {status} {filed_sha[:12]}…)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
