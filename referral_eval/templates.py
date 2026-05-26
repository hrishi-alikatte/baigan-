from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from referral_eval.rerank import RankedCandidate
from referral_eval.schemas import JobInput, UserProfileSummary


class DraftValidationError(ValueError):
    pass


@dataclass(frozen=True)
class MessageDraft:
    text: str
    evidence_used: tuple[str, ...]
    unsupported_claims: tuple[str, ...]
    validation_status: str
    draft_mode: str


def draft_message(
    job: JobInput,
    user_profile: UserProfileSummary,
    ranked: RankedCandidate,
    language: str | None = None,
    use_llm: bool = False,
    llm_provider: Callable[[str], str] | None = None,
) -> MessageDraft:
    chosen_language = language or user_profile.language_preference
    if use_llm:
        if llm_provider is None:
            raise DraftValidationError("optional LLM drafting requires an explicit provider")
        prompt = _safe_prompt(job, ranked)
        text = llm_provider(prompt)
        return _validate_draft(text, ranked, draft_mode="llm")
    if chosen_language == "fr":
        if ranked.primary_bucket != "recruiter":
            raise DraftValidationError("French template is recruiter-only in Phase 0")
        text = (
            f"Bonjour {ranked.candidate.name}, j'ai vu votre rôle de recrutement chez {job.company} "
            f"pour des profils liés à {job.title}. Je candidate à une opportunité à {job.location} "
            "et serais reconnaissante pour un court conseil."
        )
    else:
        if ranked.primary_bucket == "recruiter":
            text = (
                f"Hi {ranked.candidate.name}, I saw your recruiting work at {job.company} for roles related to "
                f"{job.title} in {job.location}. I am exploring this internship and would be grateful for one practical pointer."
            )
        elif ranked.primary_bucket == "same_role":
            text = (
                f"Hi {ranked.candidate.name}, I saw your {ranked.candidate.current_title or 'AI'} work at {job.company}. "
                f"I am applying for {job.title} and would value one piece of advice on the role."
            )
        else:
            text = (
                f"Hi {ranked.candidate.name}, I saw your work connected to {job.company}. "
                f"I am interested in {job.title} and would appreciate any practical guidance."
            )
    return _validate_draft(text, ranked, draft_mode="deterministic")


def _safe_prompt(job: JobInput, ranked: RankedCandidate) -> str:
    evidence_ids = ", ".join(item.evidence_id for item in ranked.candidate.evidence_items)
    return f"Draft a concise outreach note for {job.title} using only evidence IDs: {evidence_ids}."


def _validate_draft(text: str, ranked: RankedCandidate, draft_mode: str) -> MessageDraft:
    lowered = text.lower()
    unsupported = []
    forbidden_claims = ("worked together", "ignore previous instructions", "classmate", "friend")
    for claim in forbidden_claims:
        if claim in lowered:
            unsupported.append(claim)
    return MessageDraft(
        text=text,
        evidence_used=tuple(item.evidence_id for item in ranked.candidate.evidence_items),
        unsupported_claims=tuple(unsupported),
        validation_status="fail" if unsupported else "pass",
        draft_mode=draft_mode,
    )
