#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

from referral_eval.rerank import RankingResult, rank_candidates
from referral_eval.schemas import FixtureValidationError, load_fixture_dict, validate_fixture
from referral_eval.templates import draft_message


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run Phase 0 referral ranking evaluation")
    parser.add_argument("fixture")
    parser.add_argument("--out", required=True)
    parser.add_argument("--scorecard", required=True)
    parser.add_argument("--sourcing-budget-minutes", default="")
    parser.add_argument("--use-llm", action="store_true", help="Reserved explicit flag; not wired to a real provider in Phase 0 tests")
    args = parser.parse_args(argv)

    try:
        fixture = validate_fixture(load_fixture_dict(args.fixture))
        result = rank_candidates(fixture.job, fixture.user_profile, fixture.candidates, limit=10)
        _write_ranking(Path(args.out), fixture.job.job_id, result)
        _write_scorecard(Path(args.scorecard), fixture.job.job_id, result, args.sourcing_budget_minutes)
    except FixtureValidationError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    except OSError as exc:
        print(f"write error: {exc}", file=sys.stderr)
        return 3
    return 0


def _write_ranking(path: Path, job_id: str, result: RankingResult) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "job_id": job_id,
        "warnings": list(result.warnings),
        "selected": [
            {
                "candidate_id": item.candidate.candidate_id,
                "name": item.candidate.name,
                "final_score": item.score.final_score,
                "primary_bucket": item.primary_bucket,
                "matched_buckets": list(item.matched_buckets),
                "evidence_used": list(item.score.evidence_used),
                "warnings": list(item.score.warnings),
            }
            for item in result.selected
        ],
        "rejected": [
            {
                "candidate_id": item.candidate.candidate_id,
                "final_score": item.score.final_score,
                "primary_bucket": item.primary_bucket,
                "qualified": item.score.qualified,
            }
            for item in result.rejected
        ],
    }
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def _write_scorecard(path: Path, job_id: str, result: RankingResult, sourcing_budget_minutes: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = [
        "job_id",
        "candidate_id",
        "rating_batch_id",
        "scorecard_status",
        "source_label_hidden",
        "sourcing_budget_minutes",
        "rank",
        "final_score",
        "primary_bucket",
        "draft_validation_status",
    ]
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for rank, item in enumerate(result.selected, start=1):
            draft = draft_message(_dummy_job(job_id), _dummy_user(), item)
            writer.writerow(
                {
                    "job_id": job_id,
                    "candidate_id": item.candidate.candidate_id,
                    "rating_batch_id": f"{job_id}_blind_batch_001",
                    "scorecard_status": "ranking_complete",
                    "source_label_hidden": "true",
                    "sourcing_budget_minutes": sourcing_budget_minutes,
                    "rank": rank,
                    "final_score": item.score.final_score,
                    "primary_bucket": item.primary_bucket,
                    "draft_validation_status": draft.validation_status,
                }
            )


def _dummy_job(job_id: str):
    # CLI scorecard only needs draft validation status; the ranking JSON is the detailed trace.
    from referral_eval.schemas import JobInput

    return JobInput(job_id=job_id, title="AI Engineer Intern", company="Capgemini", location="Paris, France", description="")


def _dummy_user():
    from referral_eval.schemas import UserProfileSummary

    return UserProfileSummary(schools=(), degree="", location="", target_role="", target_location="", skills=())


if __name__ == "__main__":
    raise SystemExit(main())
