from referral_eval.scoring import score_candidate
from referral_eval.schemas import candidate_from_dict, validate_fixture, load_fixture_dict
from tests.test_schemas import valid_candidate_dict, valid_fixture_dict


def candidate(signals, text="AI Engineer at Capgemini Paris using RAG Python and LangChain.", **overrides):
    evidence = [{
        "evidence_id": "ev_score",
        "source_type": "synthetic_fixture",
        "text": text,
        "captured_at": "2026-05-26T09:00:00Z",
        "signals": signals,
    }]
    return candidate_from_dict(valid_candidate_dict(evidence_items=evidence, **overrides))


def test_same_role_with_target_company_and_skills_beats_generic_employee():
    fixture = validate_fixture(valid_fixture_dict(candidates=[
        valid_candidate_dict(candidate_id="same", evidence_items=[{"evidence_id":"ev_same","source_type":"synthetic_fixture","text":"AI Engineer at Capgemini Paris building RAG with Python and LangChain.","captured_at":"2026-05-26T09:00:00Z","signals":["same_role","target_company","target_location","rag","python","langchain"]}]),
        valid_candidate_dict(candidate_id="generic", evidence_items=[{"evidence_id":"ev_generic","source_type":"synthetic_fixture","text":"Consultant at Capgemini Paris.","captured_at":"2026-05-26T09:00:00Z","signals":["target_company","target_location"]}]),
    ]))

    same = score_candidate(fixture.job, fixture.user_profile, fixture.candidates[0])
    generic = score_candidate(fixture.job, fixture.user_profile, fixture.candidates[1])

    assert same.final_score > generic.final_score
    assert same.subscores["relevance"] >= 75
    assert "ev_same" in same.evidence_used


def test_score_above_75_requires_evidence_and_low_evidence_is_not_qualified():
    fixture = validate_fixture(valid_fixture_dict())
    low = candidate(["recruiter"], text="Recruiter.", current_company=None, location=None)
    score = score_candidate(fixture.job, fixture.user_profile, low)

    assert score.final_score < 75
    assert not score.qualified
    assert any("thin evidence" in warning for warning in score.warnings)


def test_synthetic_fixture_ranks_recruiter_and_same_role_above_generic_manual_pick():
    fixture = validate_fixture(load_fixture_dict("data/fixtures/synthetic/capgemini_ai_paris.json"))
    scores = {c.candidate_id: score_candidate(fixture.job, fixture.user_profile, c) for c in fixture.candidates}

    assert scores["cand_same_role_001"].final_score > scores["cand_manual_generic_001"].final_score
    assert scores["cand_recruiter_001"].final_score > scores["cand_low_evidence_recruiter_001"].final_score
