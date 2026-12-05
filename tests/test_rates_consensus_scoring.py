"""Consensus scoring, composite totals, validation, and structural flags for Rates_decisions."""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Rates_decisions" / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from prune_drivers import prune  # noqa: E402
from publish import (  # noqa: E402
    compute_composite_total,
    compute_consensus_scores,
    compute_economist_consensus_score,
    score_from_probs,
    validate,
)
from review.flags_rates_decisions import structural_flags  # noqa: E402


def _driver(did: str, direction: int, weight: int, day: str, surprise: int = 0) -> dict:
    return {
        "id": did,
        "title": f"Driver {did}",
        "summary": "Policy summary sentence.",
        "published_at": day,
        "observed_at": day,
        "source": "BLS",
        "source_url": f"https://www.bls.gov/news.release/{did}.htm",
        "data": {"actual": "1", "forecast": "0", "previous": "0", "delta_label": "+1"},
        "reason": "Transmission mechanism.",
        "market_validation": "Kalshi +5pp" if weight >= 5 else "unverified",
        "direction": direction,
        "weight": weight,
        "weight_breakdown": {
            "deviation": weight - surprise,
            "importance": 0,
            "surprise": surprise,
            "total": weight,
        },
    }


def _consensus_doc() -> dict:
    doc = {
        "as_of": "2026-12-05T12:00:00-05:00",
        "snapshot_date": "2026-12-05",
        "version": 1,
        "timezone": "America/Toronto",
        "meetings": {
            "fed": {
                "label": "Fed (FOMC)",
                "last_meeting": {"date": "2026-10-28", "decision": "Hold"},
                "pricing": {
                    "probabilities": {"hike": 0.96, "hold": 0.03, "cut": 0.01},
                    "probability_status": "available",
                    "source": "Kalshi",
                    "source_url": "https://api.elections.kalshi.com/x",
                    "as_of": "2026-12-05T11:55:00-05:00",
                },
            },
            "boc": {
                "label": "BOC",
                "last_meeting": {"date": "2026-10-28", "decision": "+25bp"},
                "pricing": {
                    "probabilities": {"hike": 0.92, "hold": 0.07, "cut": 0.01},
                    "probability_status": "available",
                    "source": "Kalshi",
                    "source_url": "https://api.elections.kalshi.com/y",
                    "as_of": "2026-12-05T11:55:00-05:00",
                },
            },
        },
        "betting": {
            "fed": [{
                "platform": "Polymarket",
                "probabilities": {"hike": 0.98, "hold": 0.02, "cut": 0.0},
                "status": "available",
            }],
            "boc": [{
                "platform": "Polymarket",
                "probabilities": {"hike": 0.94, "hold": 0.06, "cut": 0.0},
                "status": "available",
            }],
        },
        "consensus": {
            "fed": {
                "economist_call": "hike",
                "expected_rate": 4.125,
                "expected_rate_label": "4.00-4.25% (+25bp)",
                "poll_probabilities": {"hike": 1.0, "hold": 0.0, "cut": 0.0},
                "call_share": 1.0,
                "poll_summary": "93/93 economists expect +25bp (Reuters poll)",
                "source": "Reuters poll",
                "source_url": "https://example.org/fed-poll",
                "as_of": "2026-12-02",
            },
            "boc": {
                "economist_call": "hike",
                "expected_rate": 2.75,
                "expected_rate_label": "2.75% (+25bp)",
                "poll_probabilities": None,
                "call_share": 0.80,
                "poll_summary": "24/30 economists expect +25bp (Reuters poll)",
                "source": "Reuters poll",
                "source_url": "https://example.org/boc-poll",
                "as_of": "2026-12-04",
            },
        },
        "drivers": {
            "fed": {
                "hawkish": [_driver("f-h1", 1, 4, "2026-12-01", surprise=1),
                            _driver("f-h2", 1, 2, "2026-12-02")],
                "dovish": [_driver("f-d1", -1, 4, "2026-12-04", surprise=2)],
            },
            "boc": {
                "hawkish": [_driver("b-h1", 1, 4, "2026-12-04", surprise=1),
                            _driver("b-h2", 1, 3, "2026-12-01", surprise=1)],
                "dovish": [_driver("b-d1", -1, 1, "2026-11-29")],
            },
        },
        "total_score": {},
        "calendar": [],
    }
    for bank, base, eff in (("fed", 2, 2.0), ("boc", 6, 6.0)):
        cs = compute_consensus_scores(doc, bank)
        comp = compute_composite_total(eff, cs["consensus_score"])
        doc["total_score"][bank] = {
            "base_total": base,
            "effective_total": eff,
            "driver_band": "hold" if eff <= 3 else "lean hike",
            **cs,
            "composite_total": comp,
            "band": "lean hike" if comp < 7 else "strong hike lean",
        }
    return doc


def test_score_from_probs_boundaries_and_hold_damping():
    assert score_from_probs({"hike": 1.0, "hold": 0.0, "cut": 0.0}) == 10.0
    assert score_from_probs({"hike": 0.0, "hold": 0.0, "cut": 1.0}) == -10.0
    assert score_from_probs({"hike": 0.0, "hold": 1.0, "cut": 0.0}) == 0.0
    # 64% hold majority should sit inside [-3, +3] hold band
    assert score_from_probs({"hike": 0.35, "hold": 0.64, "cut": 0.01}) <= 3.0
    # 90%+ hike should sit solidly in strong hike lean (>= 7)
    assert score_from_probs({"hike": 0.92, "hold": 0.07, "cut": 0.01}) >= 8.5


def test_economist_consensus_variants():
    assert compute_economist_consensus_score({
        "economist_call": "hike",
        "poll_probabilities": {"hike": 1.0, "hold": 0.0, "cut": 0.0},
    }) == 10.0
    assert compute_economist_consensus_score({
        "economist_call": "hike",
        "poll_probabilities": None,
        "call_share": 0.80,
    }) == 7.6
    assert compute_economist_consensus_score({
        "economist_call": "cut",
        "poll_probabilities": None,
        "call_share": None,
    }) == -7.5
    assert compute_economist_consensus_score({"economist_call": "hold"}) == 0.0
    assert compute_economist_consensus_score({"economist_call": "unavailable"}) is None


def test_composite_validation_passes_and_catches_tampering():
    doc = _consensus_doc()
    assert validate(doc) == []
    assert structural_flags(doc) == []

    bad = json.loads(json.dumps(doc))
    bad["total_score"]["boc"]["composite_total"] = 2.0
    errs = validate(bad)
    assert any("composite_total" in e for e in errs)

    bad_band = json.loads(json.dumps(doc))
    bad_band["total_score"]["boc"]["band"] = "hold"
    errs = validate(bad_band)
    assert any("band" in e for e in errs)

    bad_poll = json.loads(json.dumps(doc))
    bad_poll["consensus"]["fed"]["poll_probabilities"] = {"hike": 0.5, "hold": 0.1, "cut": 0.0}
    errs = validate(bad_poll)
    assert any("poll_probabilities" in e for e in errs)


def test_stale_consensus_flag_emitted():
    doc = _consensus_doc()
    doc["consensus"]["boc"]["as_of"] = "2026-11-20"
    flags = structural_flags(doc)
    assert any(f["code"] == "stale_consensus" and f["field"] == "consensus.boc.as_of" for f in flags)


def test_prune_updates_composite_and_consensus_fields():
    doc = _consensus_doc()
    doc["drivers"]["fed"]["hawkish"].append(_driver("f-old", 1, 3, "2026-10-10"))
    removed = prune(doc)
    assert len(removed) == 1
    assert validate(doc) == []
