from __future__ import annotations

from dataclasses import dataclass

from referral_eval.schemas import CandidateInput, JobInput, UserProfileSummary


@dataclass(frozen=True)
class CandidateScore:
    candidate_id: str
    final_score: int
    subscores: dict[str, int]
    evidence_used: tuple[str, ...]
    warnings: tuple[str, ...]
    qualified: bool


def score_candidate(job: JobInput, user_profile: UserProfileSummary, candidate: CandidateInput) -> CandidateScore:
    evidence_text = " ".join(e.text for e in candidate.evidence_items).lower()
    signals = {s.lower() for e in candidate.evidence_items for s in e.signals}
    warnings: list[str] = []

    relevance = 0
    if "same_role" in signals:
        relevance += 35
    if _contains(candidate.current_company, job.company) or "target_company" in signals:
        relevance += 25
    if _contains(candidate.location, job.location) or "target_location" in signals:
        relevance += 15
    skill_hits = sum(1 for skill in user_profile.skills if skill.lower() in evidence_text or skill.lower() in signals)
    relevance += min(25, skill_hits * 5)
    relevance = min(relevance, 100)

    affinity = 0
    if "school_affinity" in signals or any(school.lower() in evidence_text for school in user_profile.schools):
        affinity += 50
    if _contains(candidate.location, user_profile.location):
        affinity += 10
    affinity = min(affinity, 100)

    referral_power = 0
    if "recruiter" in signals:
        referral_power += 70
    if "possible_manager" in signals:
        referral_power += 45
    if "same_role" in signals:
        referral_power += 35
    if "junior" in signals:
        referral_power += 20
    referral_power = min(referral_power, 100)

    response_likelihood = 25
    if "school_affinity" in signals:
        response_likelihood += 25
    if "junior" in signals or "same_role" in signals:
        response_likelihood += 15
    if len(evidence_text) < 40:
        response_likelihood = min(response_likelihood, 35)
    response_likelihood = min(response_likelihood, 100)

    final = round(relevance * 0.45 + referral_power * 0.25 + affinity * 0.2 + response_likelihood * 0.1)
    if len(evidence_text) < 40 or len(signals) < 2:
        final = min(final, 60)
        warnings.append("thin evidence: score capped below qualification threshold")
    qualified = final >= 30 and bool(candidate.evidence_items)
    return CandidateScore(
        candidate_id=candidate.candidate_id,
        final_score=final,
        subscores={
            "relevance": relevance,
            "affinity": affinity,
            "referral_power": referral_power,
            "response_likelihood": response_likelihood,
        },
        evidence_used=tuple(item.evidence_id for item in candidate.evidence_items),
        warnings=tuple(warnings),
        qualified=qualified,
    )


def _contains(value: str | None, needle: str | None) -> bool:
    if not value or not needle:
        return False
    return needle.lower() in value.lower() or value.lower() in needle.lower()
