from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Literal

ALLOWED_DISAGREEMENT_TAGS = frozenset(
    {
        "bad_weight",
        "bad_bucket",
        "missing_evidence_extraction",
        "thin_source_evidence",
        "subjective_preference",
    }
)

DisagreementTag = Literal[
    "bad_weight",
    "bad_bucket",
    "missing_evidence_extraction",
    "thin_source_evidence",
    "subjective_preference",
]


class CalibrationValidationError(ValueError):
    """Raised when a calibration note is malformed."""


@dataclass(frozen=True)
class CalibrationNote:
    job_id: str
    candidate_id: str
    tag: DisagreementTag
    human_note: str
    created_at: str


def calibration_note_from_dict(data: dict[str, Any]) -> CalibrationNote:
    if not isinstance(data, dict):
        raise CalibrationValidationError("calibration note must be an object")
    tag = _required_str(data, "tag")
    if tag not in ALLOWED_DISAGREEMENT_TAGS:
        raise CalibrationValidationError(f"tag must be one of {sorted(ALLOWED_DISAGREEMENT_TAGS)}")
    return CalibrationNote(
        job_id=_required_str(data, "job_id"),
        candidate_id=_required_str(data, "candidate_id"),
        tag=tag,  # type: ignore[arg-type]
        human_note=_required_str(data, "human_note"),
        created_at=_required_str(data, "created_at"),
    )


def _required_str(data: dict[str, Any], field: str) -> str:
    value = data.get(field)
    if not isinstance(value, str) or not value.strip():
        raise CalibrationValidationError(f"{field} is required")
    return value.strip()
