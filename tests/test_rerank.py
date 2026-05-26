from referral_eval.rerank import rank_candidates
from referral_eval.schemas import load_fixture_dict, validate_fixture


def test_rank_candidates_deduplicates_and_never_pads_low_evidence_candidates():
    fixture = validate_fixture(load_fixture_dict("data/fixtures/synthetic/capgemini_ai_paris.json"))

    result = rank_candidates(fixture.job, fixture.user_profile, fixture.candidates, limit=10)
    ids = [item.candidate.candidate_id for item in result.selected]

    assert "cand_same_role_001" in ids
    assert "cand_duplicate_same_role_001" not in ids
    assert "cand_low_evidence_recruiter_001" not in ids
    assert len(ids) < 10
    assert any("fewer than 10" in warning for warning in result.warnings)
    rejected_ids = [item.candidate.candidate_id for item in result.rejected]
    assert len(rejected_ids) == len(set(rejected_ids))


def test_rank_candidates_preserves_available_affinity_and_caps_recruiters():
    fixture = validate_fixture(load_fixture_dict("data/fixtures/synthetic/capgemini_ai_paris.json"))

    result = rank_candidates(fixture.job, fixture.user_profile, fixture.candidates, limit=5)
    primary_buckets = [item.primary_bucket for item in result.selected]

    assert "alumni_affinity" in primary_buckets
    assert primary_buckets.count("recruiter") <= 3
