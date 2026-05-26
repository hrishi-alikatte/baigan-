import pytest

from referral_eval.schemas import (
    CandidateInput,
    EvidenceItem,
    FixtureValidationError,
    ManualBaseline,
    UserProfileSummary,
    candidate_from_dict,
    load_fixture_dict,
    stable_evidence_hash,
    validate_fixture,
)


def valid_candidate_dict(**overrides):
    data = {
        "candidate_id": "cand_recruiter_001",
        "name": "Synthetic Recruiter",
        "profile_url": "https://example.invalid/in/synthetic-recruiter",
        "headline": "Recruiter for AI internships at Capgemini",
        "current_title": "University Recruiter",
        "current_company": "Capgemini",
        "location": "Paris, France",
        "schools": ["emlyon business school"],
        "evidence_items": [
            {
                "evidence_id": "ev_role_001",
                "source_type": "synthetic_fixture",
                "text": "University recruiter hiring AI interns in Paris for Capgemini.",
                "captured_at": "2026-05-26T09:00:00Z",
                "signals": ["recruiter", "target_company", "target_location"],
            }
        ],
        "notes": "synthetic fixture only",
        "duplicate_group_id": "dup_recruiter_001",
    }
    data.update(overrides)
    return data


def valid_fixture_dict(**overrides):
    data = {
        "job": {
            "job_id": "job_capgemini_ai_paris",
            "title": "AI Engineer Intern",
            "company": "Capgemini",
            "location": "Paris, France",
            "description": "Internship working on RAG and LLM applications.",
        },
        "user_profile": {
            "schools": ["emlyon business school"],
            "degree": "BSc Data Science",
            "location": "Lyon, France",
            "target_role": "AI Engineer Internship",
            "target_location": "Paris, France",
            "skills": ["RAG", "LLMs", "Python", "LangChain"],
            "language_preference": "en",
        },
        "candidates": [valid_candidate_dict()],
    }
    data.update(overrides)
    return data


def test_candidate_from_dict_builds_frozen_dataclass_and_hashes_evidence():
    candidate = candidate_from_dict(valid_candidate_dict())

    assert isinstance(candidate, CandidateInput)
    assert candidate.candidate_id == "cand_recruiter_001"
    assert candidate.schools == ("emlyon business school",)
    assert candidate.evidence_items[0].evidence_hash == stable_evidence_hash(
        "University recruiter hiring AI interns in Paris for Capgemini."
    )
    with pytest.raises(Exception):
        candidate.name = "mutated"


def test_candidate_requires_stable_id_and_structured_evidence_items():
    with pytest.raises(FixtureValidationError, match="candidate_id"):
        candidate_from_dict(valid_candidate_dict(candidate_id=""))

    with pytest.raises(FixtureValidationError, match="evidence_items"):
        candidate_from_dict(valid_candidate_dict(evidence_items=[]))

    with pytest.raises(FixtureValidationError, match="evidence_id"):
        candidate_from_dict(
            valid_candidate_dict(
                evidence_items=[
                    {
                        "evidence_id": "",
                        "source_type": "synthetic_fixture",
                        "text": "Recruiter text",
                        "captured_at": "2026-05-26T09:00:00Z",
                    }
                ]
            )
        )


def test_candidate_rejects_unknown_source_type_and_oversized_evidence():
    with pytest.raises(FixtureValidationError, match="source_type"):
        candidate_from_dict(
            valid_candidate_dict(
                evidence_items=[
                    {
                        "evidence_id": "ev_bad_source",
                        "source_type": "cookie_dump",
                        "text": "Recruiter text",
                        "captured_at": "2026-05-26T09:00:00Z",
                    }
                ]
            )
        )

    with pytest.raises(FixtureValidationError, match="too large"):
        candidate_from_dict(
            valid_candidate_dict(
                evidence_items=[
                    {
                        "evidence_id": "ev_too_large",
                        "source_type": "synthetic_fixture",
                        "text": "x" * 5001,
                        "captured_at": "2026-05-26T09:00:00Z",
                    }
                ]
            )
        )


def test_validate_fixture_builds_user_profile_and_rejects_duplicate_candidate_ids():
    fixture = validate_fixture(
        valid_fixture_dict(
            manual_baseline={
                "manual_picks": ["cand_recruiter_001"],
                "manual_search_duration_minutes": 22,
                "evidence_collection_duration_minutes": 18,
                "rating_batch_id": "job_capgemini_ai_paris_blind_batch_001",
                "rationales": {
                    "cand_recruiter_001": "Recruiter has explicit AI internship evidence."
                },
            },
            field_test_metadata={
                "operator": "Manaal",
                "job_source": "LinkedIn visible job page",
                "notes": "Synthetic test metadata",
            },
        )
    )

    assert isinstance(fixture.user_profile, UserProfileSummary)
    assert isinstance(fixture.manual_baseline, ManualBaseline)
    assert fixture.manual_baseline.manual_picks == ("cand_recruiter_001",)
    assert fixture.manual_baseline.manual_search_duration_minutes == 22
    assert fixture.field_test_metadata["operator"] == "Manaal"
    assert fixture.user_profile.skills == ("RAG", "LLMs", "Python", "LangChain")
    assert fixture.candidates[0].candidate_id == "cand_recruiter_001"

    duplicate = valid_candidate_dict(name="Other Synthetic")
    with pytest.raises(FixtureValidationError, match="duplicate candidate_id"):
        validate_fixture(valid_fixture_dict(candidates=[valid_candidate_dict(), duplicate]))


def test_manual_baseline_rejects_unknown_manual_pick_and_negative_duration():
    with pytest.raises(FixtureValidationError, match="unknown manual_picks candidate_id"):
        validate_fixture(
            valid_fixture_dict(
                manual_baseline={
                    "manual_picks": ["cand_missing"],
                    "manual_search_duration_minutes": 22,
                }
            )
        )

    with pytest.raises(FixtureValidationError, match="manual_search_duration_minutes"):
        validate_fixture(
            valid_fixture_dict(
                manual_baseline={
                    "manual_picks": ["cand_recruiter_001"],
                    "manual_search_duration_minutes": -1,
                }
            )
        )


def test_load_fixture_dict_reports_json_and_missing_file_errors(tmp_path):
    missing = tmp_path / "missing.json"
    with pytest.raises(FixtureValidationError, match="not found"):
        load_fixture_dict(missing)

    malformed = tmp_path / "bad.json"
    malformed.write_text("{bad json")
    with pytest.raises(FixtureValidationError, match="invalid JSON"):
        load_fixture_dict(malformed)
