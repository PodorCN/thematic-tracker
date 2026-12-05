"""The shared reviewer gate (scripts/review/) behaves identically for all trackers.

Pins: canonical bytes, committed-bundle acceptance, and every fail-closed
branch (self-review, sha mismatch, APPROVED+major, uncovered flags).
"""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

from review.core import canonical, sha_hex, toronto_today
from review.flags_rates_decisions import structural_flags
from review.freeze import freeze as shared_freeze
from review.validate_pm_review import validate as validate_review

REPO = Path(__file__).resolve().parents[1]
RATES = REPO / "Rates_decisions"
REVIEW_DIR = RATES / "review" / "2026-10-04"
RATES_CHECKS = [
    "official_policy", "pricing", "drivers",
    "market_validation", "freshness", "decision_usefulness",
]


def _spec_load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_canonical_bytes_pinned_to_committed_candidate():
    raw = (REVIEW_DIR / "candidate.json").read_bytes()
    assert canonical(json.loads(raw.decode("utf-8"))) == raw
    assert sha_hex(raw) == (REVIEW_DIR / "candidate.sha256").read_text().strip()


def test_validator_accepts_committed_approved_bundle():
    assert validate_review(
        REVIEW_DIR / "candidate.json",
        REVIEW_DIR / "pm-review.json",
        REVIEW_DIR / "structural-flags.json",
        RATES_CHECKS, True,
    ) == []


def _mutated_review(tmp_path: Path, **overrides):
    review = json.loads((REVIEW_DIR / "pm-review.json").read_text(encoding="utf-8"))
    review.update(overrides)
    path = tmp_path / "pm-review.json"
    path.write_text(json.dumps(review), encoding="utf-8")
    return path


def test_validator_rejects_self_review(tmp_path):
    path = _mutated_review(tmp_path, reviewer="self", operator="self")
    problems = validate_review(REVIEW_DIR / "candidate.json", path, None, RATES_CHECKS, False)
    assert any("different people" in p for p in problems)


def test_validator_rejects_sha_mismatch(tmp_path):
    path = _mutated_review(tmp_path, candidate_sha256="0" * 64)
    problems = validate_review(REVIEW_DIR / "candidate.json", path, None, RATES_CHECKS, False)
    assert any("mismatch" in p for p in problems)


def test_validator_rejects_approved_with_major_open(tmp_path):
    review = json.loads((REVIEW_DIR / "pm-review.json").read_text(encoding="utf-8"))
    review["findings"] = [{
        "severity": "major", "field": "drivers.fed.fed-d1.source_url",
        "issue": "secondary source used as primary evidence",
        "evidence": "candidate fed-d1 url https://example.com/x vs primary",
        "disposition": "must_fix",
    }]
    path = tmp_path / "pm-review.json"
    path.write_text(json.dumps(review), encoding="utf-8")
    problems = validate_review(
        REVIEW_DIR / "candidate.json", path,
        REVIEW_DIR / "structural-flags.json", RATES_CHECKS, True)
    assert any("must be REVISE" in p for p in problems)


def test_validator_requires_flags_coverage(tmp_path):
    review = json.loads((REVIEW_DIR / "pm-review.json").read_text(encoding="utf-8"))
    review["flags_dispositioned"] = []
    path = tmp_path / "pm-review.json"
    path.write_text(json.dumps(review), encoding="utf-8")
    flags = [{"code": "stale_pricing", "field": "meetings.fed.pricing.as_of", "message": "old"}]
    flags_path = tmp_path / "flags.json"
    flags_path.write_text(json.dumps(flags), encoding="utf-8")
    problems = validate_review(
        REVIEW_DIR / "candidate.json", path, flags_path, RATES_CHECKS, False)
    assert any("uncovered" in p for p in problems)


def test_freeze_roundtrip_in_tmp_dir(tmp_path):
    doc = {"snapshot_date": toronto_today(), "meetings": {}, "v": 1}
    src = tmp_path / "input.json"
    src.write_text(json.dumps(doc), encoding="utf-8")
    flags = tmp_path / "flags.json"
    flags.write_text("[]", encoding="utf-8")
    message, code = shared_freeze(src, tmp_path / "review", flags, toronto_today(), False)
    assert code == 0, message
    cand = tmp_path / "review" / "candidate.json"
    assert cand.read_bytes() == canonical(doc)
    assert (tmp_path / "review" / "candidate.sha256").read_text().strip() == sha_hex(cand.read_bytes())
    # Re-freeze without --force refuses (candidate immutable).
    _, code = shared_freeze(src, tmp_path / "review", flags, toronto_today(), False)
    assert code == 1


def test_rates_flags_empty_on_published_snapshot():
    snapshot = json.loads((RATES / "data" / "archive" / "2026-10-04.json").read_text(encoding="utf-8"))
    assert structural_flags(snapshot) == []


def test_rates_structure_valid_on_published_snapshot():
    publish = _spec_load("rates_publish", RATES / "scripts" / "publish.py")
    snapshot = json.loads((RATES / "data" / "archive" / "2026-10-04.json").read_text(encoding="utf-8"))
    assert publish.validate(snapshot) == []


def test_user_override_helper_rejects_placeholders_and_binds_sha(tmp_path):
    import pytest
    from review.core import write_user_override

    sha = "a" * 64
    with pytest.raises(ValueError):
        write_user_override(tmp_path, "2026-12-05", sha, "skip")
    with pytest.raises(ValueError):
        write_user_override(tmp_path, "2026-12-05", sha, "short")

    out = write_user_override(
        tmp_path,
        "2026-12-05",
        sha,
        "User explicitly confirmed skipping review",
        [{"code": "stale_pricing", "field": "meetings.fed.pricing.as_of", "message": "old"}],
    )
    assert out == tmp_path / "user-override.json"
    data = json.loads(out.read_text(encoding="utf-8"))
    assert data["override_type"] == "user_confirmed_skip"
    assert data["candidate_sha256"] == sha
    assert data["confirmed_by"] == "user"
    assert data["structural_flags_count"] == 1


def test_rates_publish_skip_review_requires_explicit_user_confirmation_and_freeze(tmp_path, monkeypatch):
    publish = _spec_load("rates_publish_override", RATES / "scripts" / "publish.py")
    today = toronto_today()
    snap = json.loads((RATES / "data" / "archive" / "2026-10-04.json").read_text(encoding="utf-8"))
    snap["snapshot_date"] = today
    # Keep timestamps fresh relative to today
    snap["as_of"] = f"{today}T12:00:00-05:00"
    for bank in ("fed", "boc"):
        snap["meetings"][bank]["pricing"]["as_of"] = f"{today}T12:00:00-05:00"
        snap["meetings"][bank]["last_meeting"]["date"] = "2026-01-01"
        for side in ("hawkish", "dovish"):
            for d in snap["drivers"][bank][side]:
                d["published_at"] = today
                d["observed_at"] = today
    # Recompute effective_total against today's date
    for bank in ("fed", "boc"):
        items = snap["drivers"][bank]["hawkish"] + snap["drivers"][bank]["dovish"]
        signed = sum(d["direction"] * d["weight"] for d in items)
        snap["total_score"][bank]["base_total"] = max(-10, min(10, signed))
        snap["total_score"][bank]["effective_total"] = float(signed)

    root = tmp_path / "Rates_decisions"
    data_dir = root / "data"
    review_dir = root / "review" / today
    data_dir.mkdir(parents=True)
    (data_dir / "current.json").write_text(json.dumps(snap, indent=2), encoding="utf-8")

    monkeypatch.setattr(publish, "ROOT", root)
    monkeypatch.setattr(publish, "DATA_DIR", data_dir)
    monkeypatch.setattr(publish, "_frontend_dirty", lambda: [])

    # 1. --skip-review without --user-confirmed fails closed
    assert publish.main(["--skip-review"]) == 1
    # 2. --skip-review with too-short confirmation fails closed
    assert publish.main(["--skip-review", "--user-confirmed", "ok"]) == 1
    # 3. --skip-review without frozen candidate fails closed (freeze still required)
    assert publish.main(["--skip-review", "--user-confirmed", "User confirmed skip for unit test"]) == 1

    # Freeze candidate cleanly
    flags_path = tmp_path / "flags.json"
    flags = structural_flags(snap)
    flags_path.write_text(json.dumps(flags), encoding="utf-8")
    _, code = shared_freeze(data_dir / "current.json", review_dir, flags_path, today, False)
    assert code == 0

    # 4. Normal publish without pm-review.json still fails closed
    assert publish.main([]) == 1
    # 5. Publish with explicit user confirmation succeeds, writes user-override.json (not pm-review.json)
    assert publish.main(["--skip-review", "--user-confirmed", "User confirmed skip for unit test"]) == 0
    assert not (review_dir / "pm-review.json").exists()
    override = json.loads((review_dir / "user-override.json").read_text(encoding="utf-8"))
    assert override["candidate_sha256"] == (review_dir / "candidate.sha256").read_text(encoding="utf-8").strip()
    assert (data_dir / "latest.json").read_bytes() == (review_dir / "candidate.json").read_bytes()
    assert (data_dir / "archive" / f"{today}.json").exists()

