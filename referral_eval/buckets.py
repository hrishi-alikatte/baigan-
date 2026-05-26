from __future__ import annotations

from referral_eval.schemas import CandidateInput

_BUCKET_PRIORITY = (
    "recruiter",
    "same_role",
    "alumni_affinity",
    "recent_junior",
    "possible_manager",
    "general_employee",
)

_SIGNAL_BUCKETS = {
    "recruiter": "recruiter",
    "same_role": "same_role",
    "school_affinity": "alumni_affinity",
    "alumni": "alumni_affinity",
    "junior": "recent_junior",
    "recent": "recent_junior",
    "possible_manager": "possible_manager",
    "manager": "possible_manager",
}


def classify_candidate(candidate: CandidateInput) -> set[str]:
    buckets: set[str] = set()
    signals = {signal.lower() for evidence in candidate.evidence_items for signal in evidence.signals}
    for signal, bucket in _SIGNAL_BUCKETS.items():
        if signal in signals:
            buckets.add(bucket)
    if not buckets:
        buckets.add("general_employee")
    return buckets


def primary_bucket(buckets: set[str]) -> str:
    for bucket in _BUCKET_PRIORITY:
        if bucket in buckets:
            return bucket
    return "general_employee"
