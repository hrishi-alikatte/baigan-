# Phase 1 Field-Test Runbook

Goal: prove the ranking win repeats across real jobs before building the extension or backend.

## Gate

Run this protocol for three real jobs. Do not tune weights from fewer than three jobs unless a result exposes a clear bug.

Pass criteria:
- System top 5 beats or matches manual top 5 in at least 2 of 3 jobs.
- Evidence collection takes under 30 minutes per job for 30-80 snippets.
- No unsupported message claims pass validation.
- Every disagreement is tagged.

## 1. Choose the job

Pick one job Manaal would realistically apply to.

Record:
- company;
- role title;
- location;
- visible job source;
- date;
- target reason.

## 2. Record manual baseline first

Manaal does her normal search before seeing system output.

Record in `manual_baseline`:
- `manual_picks`: ordered candidate IDs;
- `manual_search_duration_minutes`;
- `rationales`: one short reason per picked candidate;
- `rating_batch_id`: stable blind batch ID.

This matters because the evaluator should be compared against her real judgment, not a memory of what looked good after the system ranked it.

## 3. Collect candidate evidence

Use visible/user-provided snippets only.

Allowed:
- manually pasted visible text;
- user-selected visible text;
- synthetic fixtures.

Not allowed:
- cookie extraction;
- private endpoints;
- hidden scraping;
- automation to bypass LinkedIn controls;
- shared scraped-profile databases;
- auto-send/connect.

For each candidate, include at least one `evidence_items[]` entry with:
- stable `evidence_id`;
- `source_type`;
- raw local text;
- `captured_at`;
- `signals`.

Keep real fixtures in `data/local/`. Do not commit real candidate snippets.

## 4. Create the fixture

Copy:

```bash
cp data/local/template.real_job_fixture.example.json data/local/<job-slug>.json
```

Edit the copy with the real job and candidate pool.

## 5. Run the evaluator

```bash
python scripts/run_ranking_eval.py data/local/<job-slug>.json \
  --out outputs/rankings/<job-slug>.json \
  --scorecard outputs/scorecards/<job-slug>.csv \
  --comparison-report outputs/reports/<job-slug>.md \
  --sourcing-budget-minutes <minutes>
```

## 6. Fill post-run rating

Open:

```txt
outputs/reports/<job-slug>.md
```

Fill:
- winner: manual, system, tie;
- which system picks were better;
- which manual picks were better;
- which candidates were unsafe/thin;
- notes on missing evidence.

## 7. Tag disagreements

Use exactly one primary tag per candidate disagreement:

- `bad_weight`: right evidence, wrong scoring weight.
- `bad_bucket`: right evidence, wrong bucket/classification.
- `missing_evidence_extraction`: fixture contained evidence the system failed to use.
- `thin_source_evidence`: available evidence was too weak for a confident decision.
- `subjective_preference`: Manaal preferred someone for a valid but subjective reason.

## 8. Decide job outcome

For each job, mark:
- ranking passed: yes/no;
- sourcing passed: yes/no;
- message safety passed: yes/no.

Interpretation:
- Ranking passes, sourcing fails: build user-controlled capture next.
- Ranking fails, sourcing passes: tune scoring/evidence rules after three jobs.
- Both fail: stop extension work and reframe.
- Both pass: Phase 2 capture MVP is justified.
