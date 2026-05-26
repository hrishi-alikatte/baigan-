import pytest

from referral_eval.calibration import (
    ALLOWED_DISAGREEMENT_TAGS,
    CalibrationNote,
    CalibrationValidationError,
    calibration_note_from_dict,
)


def valid_note(**overrides):
    data = {
        "job_id": "job_capgemini_ai_paris",
        "candidate_id": "cand_recruiter_001",
        "tag": "bad_weight",
        "human_note": "Manual preferred the recruiter because hiring evidence was fresher.",
        "created_at": "2026-05-26T12:00:00Z",
    }
    data.update(overrides)
    return data


def test_calibration_note_accepts_only_registered_disagreement_tags():
    note = calibration_note_from_dict(valid_note(tag="thin_source_evidence"))

    assert isinstance(note, CalibrationNote)
    assert note.tag == "thin_source_evidence"
    assert "subjective_preference" in ALLOWED_DISAGREEMENT_TAGS

    with pytest.raises(CalibrationValidationError, match="tag"):
        calibration_note_from_dict(valid_note(tag="random_guess"))


def test_calibration_note_requires_core_fields():
    with pytest.raises(CalibrationValidationError, match="candidate_id"):
        calibration_note_from_dict(valid_note(candidate_id=""))

    with pytest.raises(CalibrationValidationError, match="human_note"):
        calibration_note_from_dict(valid_note(human_note=""))
