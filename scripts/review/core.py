"""Shared primitives for the independent-reviewer gate. Stdlib only.

Canonical form is pinned byte-identical to the former Node freezer
(JSON.stringify(doc, null, 2) + "\\n"): 2-space indent, UTF-8 raw
(ensure_ascii=False), trailing newline. Changing this function voids every
existing review, so it is pinned by tests/test_shared_reviewer.py against the
committed 2026-10-04 candidate bytes.
"""
from __future__ import annotations

import datetime as _dt
import hashlib
import json
import re as _re
from pathlib import Path
from zoneinfo import ZoneInfo

TORONTO = ZoneInfo("America/Toronto")

SCHEMA_VERSION = "1.0"
TOP_KEYS = (
    "schema_version", "reviewer", "operator", "reviewed_at", "snapshot_date",
    "candidate_sha256", "verdict", "executive_summary", "checks",
    "findings", "flags_dispositioned",
)
SEVERITIES = ("critical", "major", "minor")
DISPOSITIONS = ("fixed", "must_fix", "accepted", "next_cycle")
VERDICTS = ("APPROVED", "REVISE")
BANNED_IDENTITIES = {"self", "me", "operator", "reviewer", "ai", "agent", "opencode"}
MIN_USER_CONFIRMATION_LEN = 8
_SHA256_RE = _re.compile(r"^[0-9a-f]{64}$")


def canonical(doc: object) -> bytes:
    return (json.dumps(doc, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def sha_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def toronto_today(now: _dt.datetime | None = None) -> str:
    now = now or _dt.datetime.now(tz=TORONTO)
    return now.astimezone(TORONTO).strftime("%Y-%m-%d")


def norm_identity(name: object) -> str:
    return str(name or "").strip().lower()


def write_user_override(
    review_dir: Path,
    today: str,
    candidate_sha256: str,
    user_confirmation: str,
    flags: list[dict] | None = None,
) -> Path:
    """Record an auditable user-confirmed review skip without forging pm-review.json."""
    note = str(user_confirmation or "").strip()
    if len(note) < MIN_USER_CONFIRMATION_LEN or norm_identity(note) in BANNED_IDENTITIES | {"skip", "yes", "true", "ok"}:
        raise ValueError(
            f"user confirmation note must be explicit (>= {MIN_USER_CONFIRMATION_LEN} chars, not a placeholder)"
        )
    if not _SHA256_RE.fullmatch(candidate_sha256 or ""):
        raise ValueError("candidate_sha256 must be a 64-char hex digest")
    review_dir.mkdir(parents=True, exist_ok=True)
    override_flags = list(flags or [])
    payload = {
        "schema_version": SCHEMA_VERSION,
        "override_type": "user_confirmed_skip",
        "snapshot_date": today,
        "candidate_sha256": candidate_sha256,
        "confirmed_by": "user",
        "confirmation_note": note,
        "structural_flags_count": len(override_flags),
        "structural_flags": override_flags,
        "overridden_at": _dt.datetime.now(tz=TORONTO).replace(microsecond=0).isoformat(),
    }
    out = review_dir / "user-override.json"
    out.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return out

