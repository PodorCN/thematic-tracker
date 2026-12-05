#!/usr/bin/env python3
"""General-theme-tracker structural gate + reviewer gate + publisher.

    python3 scripts/publish.py --check          # structural check only (errors fail, flags warn)
    python3 scripts/publish.py                  # full gate, then archive snapshot
    python3 scripts/publish.py --week 2026-W40  # pin week (default: frozen candidate's week)
    python3 scripts/publish.py --skip-review --user-confirmed "..."  # ONLY with explicit user confirmation

Flow (SHA-bound, no self-review):
  1. edit data/themes/<week>/*.yaml (+ market snapshot + commentary)
  2. python3 scripts/freeze.py [--week <week>]  # builds candidate JSON, freezes to review/<today>/
  3. reviewer writes review/<today>/pm-review.json (see review/REVIEWER_AGENT.md)
     (or, ONLY with explicit user confirmation, pass --skip-review --user-confirmed "<note>"
      to record review/<today>/user-override.json instead of pm-review.json)
  4. python3 scripts/publish.py                  # validates structure + review (or explicit user override) + sha binding, then archives

Shared reviewer mechanics (freeze bytes, SHA binding, verdict coherence) live
in scripts/review/ and are identical for all trackers. Only validate() below
(structure math, mirrored from backend/validate.js) and THEME_CHECKS are
product-specific.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from review.core import (  # noqa: E402
    MIN_USER_CONFIRMATION_LEN, canonical, sha_hex, toronto_today, write_user_override,
)
from review.flags_general_theme_tracker import structural_flags  # noqa: E402
from review.validate_pm_review import validate as validate_review  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"

THEME_CHECKS = [
    "excess_math", "timing_source", "freshness",
    "readability", "theme_noise", "proxy_tradability",
]

TORONTO = ZoneInfo("America/Toronto")
_WEEK = re.compile(r"^\d{4}-W\d{2}$")
_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_HTTPS = re.compile(r"^https://")
_CJK = re.compile(r"[\u4e00-\u9fff]")
_ID = re.compile(r"^[a-z0-9-]+$")
STATUS = {"Emerging", "New", "Continuing", "Fading", "Dead"}
CONVICTION = {"High", "Med", "Low"}
HORIZON = {"Tactical 2-8w", "Cyclical 3-12m"}


def _moment(value: object) -> dt.datetime | None:
    try:
        m = dt.datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None
    if m.tzinfo is None:
        m = m.replace(tzinfo=TORONTO)
    return m


def validate(doc: dict) -> list[str]:
    errors: list[str] = []

    def fail(message: str) -> None:
        errors.append(message)

    if not isinstance(doc, dict):
        return ["candidate must be a JSON object"]
    week = doc.get("week")
    if not isinstance(week, str) or not _WEEK.match(week):
        fail(f"week must match YYYY-Www (got {week!r})")
    snap_raw = doc.get("snapshot_date")
    try:
        snap = dt.date.fromisoformat(str(snap_raw))
    except ValueError:
        fail(f"snapshot_date must be YYYY-MM-DD (got {snap_raw!r})")
        snap = None
    themes = doc.get("themes")
    if not isinstance(themes, list) or not themes:
        fail("themes is empty — nothing to publish")
        themes = []
    if len(themes) > 7:
        fail(f"{len(themes)} themes in one week (homepage shows 3-7) — demote extras")
    for i, t in enumerate(themes):
        loc = f"themes[{i}].{t.get('id', '?')}" if isinstance(t, dict) else f"themes[{i}]"
        if not isinstance(t, dict):
            fail(f"{loc} must be an object")
            continue
        for k in ("schema_v", "id", "week", "title", "status", "status_note",
                  "conviction", "horizon", "created_at", "updated_at",
                  "summary", "chain", "body_text", "performance", "series", "proxies",
                  "events", "depends_on", "theme_vs_noise"):
            if t.get(k) is None:
                fail(f"{loc} missing required field: {k}")
        if t.get("schema_v") != 1:
            fail(f"{loc}.schema_v must be 1")
        if t.get("id") and not _ID.match(str(t["id"])):
            fail(f"{loc}.id must be slug")
        if t.get("status") and t["status"] not in STATUS:
            fail(f"{loc}.status bad: {t['status']}")
        if t.get("conviction") and t["conviction"] not in CONVICTION:
            fail(f"{loc}.conviction bad: {t['conviction']}")
        if t.get("horizon") and t["horizon"] not in HORIZON:
            fail(f"{loc}.horizon bad: {t['horizon']}")
        chain = t.get("chain")
        if not isinstance(chain, list) or not 3 <= len(chain) <= 5:
            fail(f"{loc}.chain must be 3-5 steps (got {len(chain) if isinstance(chain, list) else chain!r})")
        else:
            for j, s in enumerate(chain):
                lab = s.get("label") if isinstance(s, dict) else None
                if not lab:
                    fail(f"{loc}.chain[{j}].label missing")
                else:
                    if len(_CJK.findall(lab)) > 0:
                        fail(f"{loc}.chain[{j}].label has non-English chars — English-only")
                    if len(re.findall(r"\S+", _CJK.sub(" ", lab))) > 12:
                        fail(f"{loc}.chain[{j}].label over 12 words")
                when = s.get("when") if isinstance(s, dict) else None
                if not when or not isinstance(when, str):
                    fail(f"{loc}.chain[{j}].when missing")
                elif len(_CJK.findall(when)) > 0 or len(when) > 20:
                    fail(f"{loc}.chain[{j}].when must be a short English date label (<= 20 chars)")
                det = s.get("detail") if isinstance(s, dict) else None
                if not det:
                    fail(f"{loc}.chain[{j}].detail missing")
                else:
                    if len(_CJK.findall(det)) > 0:
                        fail(f"{loc}.chain[{j}].detail has non-English chars — English-only")
                    if len(re.findall(r"\S+", _CJK.sub(" ", det))) > 30:
                        fail(f"{loc}.chain[{j}].detail over 30 words")
        summ = t.get("summary") or ""
        if len(_CJK.findall(summ)) > 0:
            fail(f"{loc}.summary has non-English chars — English-only")
        if len(re.findall(r"\S+", _CJK.sub(" ", summ))) > 100:
            fail(f"{loc}.summary EN words > 100 (pre-click overview budget)")
        body = t.get("body_text") or ""
        if len(_CJK.findall(body)) > 900:
            fail(f"{loc}.body_text CJK > 900 (>5min total)")
        en_words = len(re.findall(r"\S+", _CJK.sub(" ", body)))
        if en_words > 200:
            fail(f"{loc}.body_text EN words > 200 (>2min core)")
        expl = t.get("explainer") or ""
        expl_words = len(re.findall(r"\S+", _CJK.sub(" ", str(expl)))) if isinstance(expl, str) else 0
        if en_words + expl_words > 500:
            fail(f"{loc}.body+explainer EN words > 500 (>5min total)")
        p = t.get("performance") or {}
        for k in ("ret_1w", "ret_1m", "ret_ytd", "benchmark_ret_1w",
                  "benchmark_ret_1m", "benchmark_ret_ytd",
                  "excess_1w", "excess_1m", "excess_ytd", "proxy_price"):
            if not isinstance(p.get(k), (int, float)):
                fail(f"{loc}.performance.{k} must be number")
        for suffix in ("1w", "1m", "ytd"):
            ret, bret, exc = p.get(f"ret_{suffix}"), p.get(f"benchmark_ret_{suffix}"), p.get(f"excess_{suffix}")
            if isinstance(ret, (int, float)) and isinstance(bret, (int, float)) \
                    and isinstance(exc, (int, float)) and abs(exc - (ret - bret)) > 0.2:
                fail(f"{loc}.performance.excess_{suffix} mismatch "
                     f"({exc} vs {(ret - bret):.2f}, >0.2pp)")
        if not p.get("as_of_utc") or not p.get("source") or not p.get("benchmark_rationale"):
            fail(f"{loc}.performance needs as_of_utc + source + benchmark_rationale")
        as_of = _moment(p.get("as_of_utc")) if p.get("as_of_utc") else None
        if p.get("as_of_utc") and as_of is None:
            fail(f"{loc}.performance.as_of_utc not ISO8601")
        elif as_of is not None and snap is not None:
            if (snap - as_of.astimezone(TORONTO).date()).days > 7:
                fail(f"{loc}.performance.as_of_utc stale (>7d vs snapshot_date)")
        if not isinstance(t.get("series"), list) or len(t["series"]) < 2:
            fail(f"{loc}.series needs >= 2 points")
        proxies = t.get("proxies")
        if not isinstance(proxies, list) or not 1 <= len(proxies) <= 3:
            fail(f"{loc}.proxies count must be 1-3")
        else:
            for j, px in enumerate(proxies):
                for k in ("ticker", "name", "type", "region",
                          "liquidity_note", "why_represents", "tracking_gap"):
                    if not (isinstance(px, dict) and px.get(k)):
                        fail(f"{loc}.proxies[{j}].{k} missing")
                if isinstance(px, dict) and px.get("type") == "ETF" and not px.get("expense"):
                    fail(f"{loc}.proxies[{j}].expense required for ETF")
        events = t.get("events")
        if not isinstance(events, list) or not events:
            fail(f"{loc}.events empty — UNPUBLISHABLE")
        else:
            for j, ev in enumerate(events):
                ef = f"{loc}.events[{j}]"
                if not (isinstance(ev, dict) and ev.get("event_time_utc")):
                    fail(f"{ef} missing event_time_utc — UNPUBLISHABLE")
                elif _moment(ev.get("event_time_utc")) is None:
                    fail(f"{ef}.event_time_utc not ISO8601")
                if not (isinstance(ev, dict) and ev.get("source")):
                    fail(f"{ef} missing source — UNPUBLISHABLE")
                url = ev.get("url") if isinstance(ev, dict) else None
                if not (isinstance(url, str) and _HTTPS.match(url)):
                    fail(f"{ef}.url must be https://")
                # Event returns are reviewer-required going forward; machine only
                # type-checks when present so existing bundles stay green.
                if isinstance(ev, dict):
                    for k in ("proxy_ret", "benchmark_ret"):
                        if ev.get(k) is not None and not isinstance(ev.get(k), (int, float)):
                            fail(f"{ef}.{k} must be number (pct)")
                    if (ev.get("proxy_ret") is not None or ev.get("benchmark_ret") is not None) \
                            and not ev.get("return_window"):
                        fail(f"{ef}.return_window required when returns are given")
        depends = t.get("depends_on")
        if not isinstance(depends, list) or not depends:
            fail(f"{loc}.depends_on empty — no next catalyst, demote to Noise")
        else:
            for j, d in enumerate(depends):
                for k in ("event_name", "due_date", "why_matters", "if_bull", "if_bear"):
                    if not (isinstance(d, dict) and d.get(k)):
                        fail(f"{loc}.depends_on[{j}].{k} missing")
        vn = t.get("theme_vs_noise") or {}
        keys = ("persistence", "breadth", "volume_confirm",
                "falsifiable_catalyst", "repricing_logic")
        count = sum(1 for k in keys if vn.get(k) is True)
        if vn.get("score") != count:
            fail(f"{loc}.theme_vs_noise.score={vn.get('score')} but true-count={count}")
    ms = doc.get("market_snapshot")
    if isinstance(ms, dict) and ms.get("week") != week:
        fail(f"market_snapshot.week {ms.get('week')!r} != candidate week {week!r}")
    cm = doc.get("commentary")
    if isinstance(cm, dict) and cm.get("week") != week:
        fail(f"commentary.week {cm.get('week')!r} != candidate week {week!r}")
    return errors


def _build(week: str | None, snapshot_date: str) -> dict:
    cmd = ["node", str(ROOT / "scripts" / "build_candidate.mjs"),
           "--snapshot-date", snapshot_date]
    if week:
        cmd += ["--week", week]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print(res.stdout + res.stderr)
        raise SystemExit(res.returncode or 1)
    return json.loads(res.stdout)


def _frontend_dirty() -> list[str] | None:
    watched = ["general-theme-tracker/index.html", "general-theme-tracker/frontend/src/",
               "general-theme-tracker/backend/", "general-theme-tracker/scripts/",
               "general-theme-tracker/frontend/vite.config.ts",
               "general-theme-tracker/frontend/tailwind.config.js"]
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
    parser.add_argument("--week", default=None, help="YYYY-Www (default: latest)")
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

    today = toronto_today()

    if args.check:
        doc = _build(args.week, today)
        errors = validate(doc)
        flags = structural_flags(doc)
        if errors:
            print("✗ structural validation failed:")
            for error in errors:
                print(f"  - {error}")
            return 1
        print(f"✓ structure valid (week={doc.get('week')} themes={len(doc.get('themes') or [])})")
        if flags:
            print(f"! {len(flags)} structural flag(s) need reviewer disposition:")
            for flag in flags:
                print(f"  ! [{flag['code']}] {flag['field']}: {flag['message']}")
        else:
            print("✓ no structural flags")
        return 0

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
            print(f"  - missing review/{today}/{path.name}")
        print("  Flow: python3 scripts/freeze.py -> reviewer writes pm-review.json "
              "(see review/REVIEWER_AGENT.md) -> python3 scripts/publish.py")
        return 1
    try:
        frozen = json.loads(cand_path.read_text(encoding="utf-8"))
    except ValueError as exc:
        print(f"✗ frozen candidate is not valid JSON: {exc}")
        return 1
    if frozen.get("snapshot_date") != today:
        print(f"✗ frozen candidate snapshot_date is {frozen.get('snapshot_date') or '(missing)'} "
              f"but today (Toronto) is {today}.")
        print("  Re-run freeze (which voids prior review), then publish.")
        return 1

    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "rebuilt.json"
        res = subprocess.run(
            ["node", str(ROOT / "scripts" / "build_candidate.mjs"),
             "--week", str(frozen.get("week")),
             "--snapshot-date", str(frozen.get("snapshot_date")),
             "--out", str(src)], capture_output=True, text=True)
        if res.returncode != 0:
            print(res.stdout + res.stderr)
            return 1
        try:
            current = json.loads(src.read_text(encoding="utf-8"))
        except ValueError as exc:
            print(f"✗ rebuilt candidate is not valid JSON: {exc}")
            return 1

    errors = validate(current)
    flags = structural_flags(current)
    if errors:
        print("✗ structural validation failed:")
        for error in errors:
            print(f"  - {error}")
        return 1
    print(f"✓ structure valid (week={current.get('week')} themes={len(current.get('themes') or [])})")

    cand_bytes = cand_path.read_bytes()
    filed_sha = sha_path.read_text(encoding="utf-8").strip()
    if sha_hex(cand_bytes) != filed_sha:
        print("✗ candidate.sha256 does not match candidate.json bytes — candidate was "
              "edited after freezing. Re-freeze.")
        return 1
    if sha_hex(canonical(current)) != filed_sha:
        print("✗ data/themes bundle differs from frozen candidate (canonical sha mismatch).")
        print("  Any edit after freeze voids the review — re-run freeze with --force and re-review.")
        return 1

    if not args.skip_review:
        problems = validate_review(cand_path, pm_path, flags_path, THEME_CHECKS, True)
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
        print(f"⚠ reviewer gate skipped by explicit user confirmation -> review/{today}/{override_path.name}")

    archive_path = DATA_DIR / "archive" / f"{today}.json"
    archive_path.parent.mkdir(parents=True, exist_ok=True)
    archive_path.write_bytes(cand_bytes)
    (DATA_DIR / "latest.json").write_bytes(cand_bytes)
    status = "user-confirmed override" if args.skip_review else "reviewed candidate"
    print(f"✓ published snapshot {today} (week={current.get('week')}, "
          f"bytes == {status} {filed_sha[:12]}…)")
    print("  archive + latest.json updated (static index.html reads ./data/latest.json)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
