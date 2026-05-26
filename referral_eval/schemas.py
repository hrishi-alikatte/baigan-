from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal

_ALLOWED_SOURCE_TYPES = {"manual_paste", "selected_visible_text", "synthetic_fixture"}
_MAX_EVIDENCE_TEXT_CHARS = 5000
_MAX_JOB_DESCRIPTION_CHARS = 20000


class FixtureValidationError(ValueError):
    """Raised when a fixture is missing required fields or violates limits."""


@dataclass(frozen=True)
class EvidenceItem:
    evidence_id: str
    source_type: Literal["manual_paste", "selected_visible_text", "synthetic_fixture"]
    text: str
    captured_at: str
    signals: tuple[str, ...] = ()
    evidence_hash: str = ""


@dataclass(frozen=True)
class CandidateInput:
    candidate_id: str
    name: str
    profile_url: str | None
    headline: str | None
    current_title: str | None
    current_company: str | None
    location: str | None
    schools: tuple[str, ...]
    evidence_items: tuple[EvidenceItem, ...]
    notes: str | None = None
    duplicate_group_id: str | None = None


@dataclass(frozen=True)
class UserProfileSummary:
    schools: tuple[str, ...]
    degree: str
    location: str
    target_role: str
    target_location: str
    skills: tuple[str, ...]
    language_preference: Literal["en", "fr"] = "en"


@dataclass(frozen=True)
class JobInput:
    job_id: str
    title: str
    company: str
    location: str | None
    description: str


@dataclass(frozen=True)
class ManualBaseline:
    manual_picks: tuple[str, ...] = ()
    manual_search_duration_minutes: int | None = None
    evidence_collection_duration_minutes: int | None = None
    rating_batch_id: str | None = None
    rationales: dict[str, str] | None = None


@dataclass(frozen=True)
class EvaluationFixture:
    job: JobInput
    user_profile: UserProfileSummary
    candidates: tuple[CandidateInput, ...]
    manual_baseline: ManualBaseline | None = None
    field_test_metadata: dict[str, str] | None = None


def stable_evidence_hash(text: str) -> str:
    normalized = " ".join(text.split()).strip().lower()
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()[:16]


def load_fixture_dict(path: str | Path) -> dict[str, Any]:
    fixture_path = Path(path)
    if not fixture_path.exists():
        raise FixtureValidationError(f"fixture not found: {fixture_path}")
    try:
        data = json.loads(fixture_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise FixtureValidationError(f"invalid JSON in {fixture_path}: {exc.msg}") from exc
    if not isinstance(data, dict):
        raise FixtureValidationError("fixture root must be a JSON object")
    return data


def candidate_from_dict(data: dict[str, Any]) -> CandidateInput:
    if not isinstance(data, dict):
        raise FixtureValidationError("candidate must be an object")
    candidate_id = _required_str(data, "candidate_id")
    name = _required_str(data, "name")
    evidence_raw = data.get("evidence_items")
    if not isinstance(evidence_raw, list) or not evidence_raw:
        raise FixtureValidationError(f"candidate {candidate_id}: evidence_items must be a non-empty list")
    evidence_items = tuple(_evidence_from_dict(candidate_id, item) for item in evidence_raw)
    return CandidateInput(
        candidate_id=candidate_id,
        name=name,
        profile_url=_optional_str(data, "profile_url"),
        headline=_optional_str(data, "headline"),
        current_title=_optional_str(data, "current_title"),
        current_company=_optional_str(data, "current_company"),
        location=_optional_str(data, "location"),
        schools=_tuple_of_str(data.get("schools", []), "schools"),
        evidence_items=evidence_items,
        notes=_optional_str(data, "notes"),
        duplicate_group_id=_optional_str(data, "duplicate_group_id"),
    )


def validate_fixture(data: dict[str, Any]) -> EvaluationFixture:
    if not isinstance(data, dict):
        raise FixtureValidationError("fixture must be an object")
    job = _job_from_dict(_required_obj(data, "job"))
    user_profile = _user_profile_from_dict(_required_obj(data, "user_profile"))
    raw_candidates = data.get("candidates")
    if not isinstance(raw_candidates, list) or not raw_candidates:
        raise FixtureValidationError("candidates must be a non-empty list")
    candidates = tuple(candidate_from_dict(item) for item in raw_candidates)
    seen: set[str] = set()
    for candidate in candidates:
        if candidate.candidate_id in seen:
            raise FixtureValidationError(f"duplicate candidate_id: {candidate.candidate_id}")
        seen.add(candidate.candidate_id)
    manual_baseline = _manual_baseline_from_dict(data.get("manual_baseline"), seen)
    field_test_metadata = _metadata_from_dict(data.get("field_test_metadata"), "field_test_metadata")
    return EvaluationFixture(
        job=job,
        user_profile=user_profile,
        candidates=candidates,
        manual_baseline=manual_baseline,
        field_test_metadata=field_test_metadata,
    )


def _manual_baseline_from_dict(data: Any, candidate_ids: set[str]) -> ManualBaseline | None:
    if data is None:
        return None
    if not isinstance(data, dict):
        raise FixtureValidationError("manual_baseline must be an object")
    manual_picks = _tuple_of_str(data.get("manual_picks", []), "manual_picks")
    for candidate_id in manual_picks:
        if candidate_id not in candidate_ids:
            raise FixtureValidationError(f"unknown manual_picks candidate_id: {candidate_id}")
    rationales = _metadata_from_dict(data.get("rationales"), "rationales")
    if rationales:
        for candidate_id in rationales:
            if candidate_id not in candidate_ids:
                raise FixtureValidationError(f"unknown rationales candidate_id: {candidate_id}")
    return ManualBaseline(
        manual_picks=manual_picks,
        manual_search_duration_minutes=_optional_nonnegative_int(data, "manual_search_duration_minutes"),
        evidence_collection_duration_minutes=_optional_nonnegative_int(data, "evidence_collection_duration_minutes"),
        rating_batch_id=_optional_str(data, "rating_batch_id"),
        rationales=rationales,
    )


def _evidence_from_dict(candidate_id: str, data: Any) -> EvidenceItem:
    if not isinstance(data, dict):
        raise FixtureValidationError(f"candidate {candidate_id}: evidence item must be an object")
    evidence_id = _required_str(data, "evidence_id")
    source_type = _required_str(data, "source_type")
    if source_type not in _ALLOWED_SOURCE_TYPES:
        raise FixtureValidationError(f"candidate {candidate_id} evidence {evidence_id}: invalid source_type {source_type}")
    text = _required_str(data, "text")
    if len(text) > _MAX_EVIDENCE_TEXT_CHARS:
        raise FixtureValidationError(f"candidate {candidate_id} evidence {evidence_id}: text too large")
    captured_at = _required_str(data, "captured_at")
    evidence_hash = _optional_str(data, "evidence_hash") or stable_evidence_hash(text)
    return EvidenceItem(
        evidence_id=evidence_id,
        source_type=source_type,  # type: ignore[arg-type]
        text=text,
        captured_at=captured_at,
        signals=_tuple_of_str(data.get("signals", []), "signals"),
        evidence_hash=evidence_hash,
    )


def _job_from_dict(data: dict[str, Any]) -> JobInput:
    description = _required_str(data, "description")
    if len(description) > _MAX_JOB_DESCRIPTION_CHARS:
        raise FixtureValidationError("job description too large")
    return JobInput(
        job_id=_required_str(data, "job_id"),
        title=_required_str(data, "title"),
        company=_required_str(data, "company"),
        location=_optional_str(data, "location"),
        description=description,
    )


def _user_profile_from_dict(data: dict[str, Any]) -> UserProfileSummary:
    language = data.get("language_preference", "en")
    if language not in {"en", "fr"}:
        raise FixtureValidationError("language_preference must be 'en' or 'fr'")
    return UserProfileSummary(
        schools=_tuple_of_str(data.get("schools", []), "schools"),
        degree=_required_str(data, "degree"),
        location=_required_str(data, "location"),
        target_role=_required_str(data, "target_role"),
        target_location=_required_str(data, "target_location"),
        skills=_tuple_of_str(data.get("skills", []), "skills"),
        language_preference=language,  # type: ignore[arg-type]
    )


def _required_obj(data: dict[str, Any], field: str) -> dict[str, Any]:
    value = data.get(field)
    if not isinstance(value, dict):
        raise FixtureValidationError(f"{field} must be an object")
    return value


def _required_str(data: dict[str, Any], field: str) -> str:
    value = data.get(field)
    if not isinstance(value, str) or not value.strip():
        raise FixtureValidationError(f"{field} is required")
    return value.strip()


def _optional_str(data: dict[str, Any], field: str) -> str | None:
    value = data.get(field)
    if value is None:
        return None
    if not isinstance(value, str):
        raise FixtureValidationError(f"{field} must be a string")
    stripped = value.strip()
    return stripped or None


def _optional_nonnegative_int(data: dict[str, Any], field: str) -> int | None:
    value = data.get(field)
    if value is None:
        return None
    if not isinstance(value, int) or isinstance(value, bool) or value < 0:
        raise FixtureValidationError(f"{field} must be a non-negative integer")
    return value


def _metadata_from_dict(value: Any, field: str) -> dict[str, str] | None:
    if value is None:
        return None
    if not isinstance(value, dict):
        raise FixtureValidationError(f"{field} must be an object")
    output: dict[str, str] = {}
    for key, item in value.items():
        if not isinstance(key, str) or not key.strip():
            raise FixtureValidationError(f"{field} keys must be non-empty strings")
        if not isinstance(item, str) or not item.strip():
            raise FixtureValidationError(f"{field} values must be non-empty strings")
        output[key.strip()] = item.strip()
    return output


def _tuple_of_str(value: Any, field: str) -> tuple[str, ...]:
    if value is None:
        return ()
    if not isinstance(value, list):
        raise FixtureValidationError(f"{field} must be a list of strings")
    output: list[str] = []
    for item in value:
        if not isinstance(item, str) or not item.strip():
            raise FixtureValidationError(f"{field} must contain only non-empty strings")
        output.append(item.strip())
    return tuple(output)
