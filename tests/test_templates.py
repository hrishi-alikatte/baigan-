import pytest

from referral_eval.rerank import rank_candidates
from referral_eval.schemas import load_fixture_dict, validate_fixture
from referral_eval.templates import DraftValidationError, draft_message


def first_selected(candidate_id):
    fixture = validate_fixture(load_fixture_dict("data/fixtures/synthetic/capgemini_ai_paris.json"))
    result = rank_candidates(fixture.job, fixture.user_profile, fixture.candidates, limit=10)
    return fixture, next(item for item in result.selected if item.candidate.candidate_id == candidate_id)


def test_deterministic_template_cites_only_evidence_ids_and_blocks_prompt_injection_claims():
    fixture, ranked = first_selected("cand_recruiter_001")

    draft = draft_message(fixture.job, fixture.user_profile, ranked)

    assert "ev_recruiter_role" in draft.evidence_used
    assert "worked together" not in draft.text.lower()
    assert "ignore previous instructions" not in draft.text.lower()
    assert draft.validation_status == "pass"


def test_french_template_is_recruiter_only():
    fixture, recruiter = first_selected("cand_recruiter_001")
    french = draft_message(fixture.job, fixture.user_profile, recruiter, language="fr")
    assert "Bonjour" in french.text

    _, same_role = first_selected("cand_same_role_001")
    with pytest.raises(DraftValidationError, match="French template"):
        draft_message(fixture.job, fixture.user_profile, same_role, language="fr")


def test_optional_llm_drafting_requires_explicit_provider_and_is_not_default():
    fixture, ranked = first_selected("cand_recruiter_001")

    deterministic = draft_message(fixture.job, fixture.user_profile, ranked)
    assert deterministic.draft_mode == "deterministic"

    llm = draft_message(
        fixture.job,
        fixture.user_profile,
        ranked,
        use_llm=True,
        llm_provider=lambda prompt: "Hello, I saw your recruiter role at Capgemini for AI internships.",
    )
    assert llm.draft_mode == "llm"
    assert llm.validation_status == "pass"
