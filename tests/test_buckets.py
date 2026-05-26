from referral_eval.buckets import classify_candidate, primary_bucket
from referral_eval.schemas import candidate_from_dict
from tests.test_schemas import valid_candidate_dict


def candidate_with_signals(signals, **overrides):
    evidence = [{
        "evidence_id": "ev",
        "source_type": "synthetic_fixture",
        "text": "Synthetic evidence text for bucket classification.",
        "captured_at": "2026-05-26T09:00:00Z",
        "signals": signals,
    }]
    return candidate_from_dict(valid_candidate_dict(evidence_items=evidence, **overrides))


def test_classifies_candidates_into_supported_buckets():
    assert "recruiter" in classify_candidate(candidate_with_signals(["recruiter"]))
    assert "same_role" in classify_candidate(candidate_with_signals(["same_role"]))
    assert "alumni_affinity" in classify_candidate(candidate_with_signals(["school_affinity"]))
    assert "recent_junior" in classify_candidate(candidate_with_signals(["junior"]))
    assert "possible_manager" in classify_candidate(candidate_with_signals(["possible_manager"]))


def test_candidate_can_match_multiple_buckets_and_primary_bucket_is_deterministic():
    candidate = candidate_with_signals(["school_affinity", "same_role", "recruiter"])

    assert classify_candidate(candidate) == {"recruiter", "same_role", "alumni_affinity"}
    assert primary_bucket(classify_candidate(candidate)) == "recruiter"


def test_unsupported_candidate_gets_general_employee_bucket():
    candidate = candidate_with_signals(["target_company"])

    assert classify_candidate(candidate) == {"general_employee"}
    assert primary_bucket(classify_candidate(candidate)) == "general_employee"
