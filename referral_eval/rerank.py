from __future__ import annotations

from dataclasses import dataclass

from referral_eval.buckets import classify_candidate, primary_bucket
from referral_eval.schemas import CandidateInput, JobInput, UserProfileSummary
from referral_eval.scoring import CandidateScore, score_candidate


@dataclass(frozen=True)
class RankedCandidate:
    candidate: CandidateInput
    score: CandidateScore
    matched_buckets: tuple[str, ...]
    primary_bucket: str


@dataclass(frozen=True)
class RankingResult:
    selected: tuple[RankedCandidate, ...]
    rejected: tuple[RankedCandidate, ...]
    warnings: tuple[str, ...]


def rank_candidates(
    job: JobInput,
    user_profile: UserProfileSummary,
    candidates: tuple[CandidateInput, ...],
    limit: int = 10,
) -> RankingResult:
    ranked = [_rank_one(job, user_profile, candidate) for candidate in candidates]
    deduped, duplicate_rejects = _dedupe_keep_best(ranked)
    qualified = sorted((r for r in deduped if r.score.qualified), key=_sort_key)
    selected: list[RankedCandidate] = []
    recruiter_count = 0
    for item in qualified:
        if len(selected) >= limit:
            break
        if item.primary_bucket == "recruiter" and recruiter_count >= 3:
            continue
        selected.append(item)
        if item.primary_bucket == "recruiter":
            recruiter_count += 1

    # Preserve an available affinity contact when it is qualified and within the requested portfolio size.
    if not any(item.primary_bucket == "alumni_affinity" for item in selected):
        affinity = next((item for item in qualified if item.primary_bucket == "alumni_affinity"), None)
        if affinity and affinity not in selected and len(selected) >= limit and selected:
            selected[-1] = affinity
        elif affinity and affinity not in selected and len(selected) < limit:
            selected.append(affinity)

    selected_ids = {item.candidate.candidate_id for item in selected}
    rejected_by_id: dict[str, RankedCandidate] = {}
    for item in ranked:
        if item.candidate.candidate_id not in selected_ids:
            rejected_by_id[item.candidate.candidate_id] = item
    for item in duplicate_rejects:
        if item.candidate.candidate_id not in selected_ids:
            rejected_by_id[item.candidate.candidate_id] = item
    rejected = tuple(rejected_by_id.values())
    warnings: list[str] = []
    if len(selected) < limit:
        warnings.append(f"fewer than 10 qualified candidates: selected {len(selected)} of requested {limit}")
    return RankingResult(selected=tuple(selected), rejected=rejected, warnings=tuple(warnings))


def _rank_one(job: JobInput, user_profile: UserProfileSummary, candidate: CandidateInput) -> RankedCandidate:
    buckets = classify_candidate(candidate)
    return RankedCandidate(
        candidate=candidate,
        score=score_candidate(job, user_profile, candidate),
        matched_buckets=tuple(sorted(buckets)),
        primary_bucket=primary_bucket(buckets),
    )


def _dedupe_keep_best(items: list[RankedCandidate]) -> tuple[list[RankedCandidate], list[RankedCandidate]]:
    best_by_key: dict[str, RankedCandidate] = {}
    rejected: list[RankedCandidate] = []
    for item in items:
        key = item.candidate.duplicate_group_id or _fallback_key(item.candidate)
        current = best_by_key.get(key)
        if current is None or item.score.final_score > current.score.final_score:
            if current is not None:
                rejected.append(current)
            best_by_key[key] = item
        else:
            rejected.append(item)
    return list(best_by_key.values()), rejected


def _fallback_key(candidate: CandidateInput) -> str:
    if candidate.profile_url:
        return candidate.profile_url.lower()
    return "|".join(
        (candidate.name, candidate.current_company or "", candidate.current_title or "")
    ).lower()


def _sort_key(item: RankedCandidate) -> tuple[int, str]:
    return (-item.score.final_score, item.candidate.candidate_id)
