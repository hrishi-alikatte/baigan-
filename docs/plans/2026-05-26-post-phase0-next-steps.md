# Post-Phase 0 Referral Copilot Implementation Plan

> **For Hermes:** Use subagent-driven-development skill to implement this plan task-by-task.

**Goal:** Convert the Phase 0 ranking win into a repeatable field-test workflow, then build the smallest compliant product surface that reduces manual evidence collection without jumping into unsafe LinkedIn automation.

**Architecture:** Keep the evaluator local-first and deterministic. Phase 1 adds evaluation discipline, fixture tooling, calibration notes, and a concierge workflow. Phase 2 adds a user-controlled Chrome extension capture surface only after the field harness proves repeated value across multiple jobs.

**Tech Stack:** Python 3.11+ stdlib package, pytest, CSV/JSON local outputs, future Chrome extension with local storage only.

---

## Current Read

Phase 0 has crossed the first gate: on at least one real exercise, the ranker beat Manaal's manual ordering.

Do not interpret this as permission to build the full extension/backend yet. Interpret it as permission to make the experiment repeatable and remove the biggest bottleneck: collecting enough visible, user-provided evidence quickly.

The next phase is Phase 1: Field Evidence Lab.

---

## Phase Roadmap

### Phase 1: Field Evidence Lab, local-first

**Purpose:** Prove the ranking win repeats across real jobs and produce calibration data without platform risk.

**Success criteria:**
- 3 real jobs tested.
- For each job, Manaal/manual baseline is recorded before seeing system output.
- System top 5 beats or matches manual top 5 in at least 2 of 3 jobs.
- Evidence collection time stays under 30 minutes per job for 30-80 candidate snippets.
- No unsupported message claims pass validation.
- Every ranking disagreement is tagged as one of: bad weight, bad bucket, missing evidence extraction, thin source evidence, subjective preference.

**Build only:**
- field-test fixture template;
- manual-baseline capture fields;
- comparison report generator;
- calibration log;
- privacy-safe trace improvements.

**Do not build yet:**
- Chrome extension;
- backend API;
- SQLite;
- LinkedIn automation;
- auto-send/connect;
- shared profile database.

### Phase 2: User-Controlled Capture MVP

**Purpose:** Reduce evidence collection time while staying inside explicit user-controlled capture.

**Entry criteria:** Phase 1 passes on 3 jobs.

**Build:**
- Chrome extension side panel or lightweight local UI;
- user clicks/selects visible text and saves it;
- local-only candidate workspace;
- export to the existing JSON fixture format;
- clear capture disclosure;
- no hidden background collection.

**Success criteria:**
- Evidence collection time drops by at least 50%.
- Ranking quality does not regress.
- Users understand what was saved and can delete/export it.

### Phase 3: Guided Outreach Workspace

**Purpose:** Turn ranked contacts into safe, useful next actions.

**Entry criteria:** Phase 2 reduces collection time and preserves ranking quality.

**Build:**
- per-candidate evidence-backed message drafts;
- manual copy button, no auto-send;
- coffee-chat vs recruiter vs same-role variants;
- reply/outcome fields;
- calibration loop from outcomes back into scorecards.

### Phase 4: Backend-Assisted Architecture Review

**Purpose:** Only after local workflow proves repeated value, design backend/API/storage for multi-user beta.

**Entry criteria:** 5-10 successful job workflows and clear need for sync or collaboration.

**Build:**
- API contracts;
- local-first sync model;
- deletion/export semantics;
- auth;
- privacy model;
- cost model;
- LinkedIn-approved path research.

---

## Implementation Tasks for Phase 1

### Task 1: Add a field-test fixture template

**Objective:** Make real-job data entry consistent without committing private candidate snippets.

**Files:**
- Create: `data/local/template.real_job_fixture.example.json`
- Test: `tests/test_schemas.py`

**Step 1: Add an example local fixture template**

Create a JSON template with:
- `job`;
- `user_profile`;
- `manual_baseline`;
- `candidates`;
- `field_test_metadata`.

The template must use fake data and be safe to commit if needed, but should live under `data/local/` so real copies stay ignored.

**Step 2: Add schema support for manual baseline metadata**

Extend `referral_eval/schemas.py` with explicit validators for optional fields:
- manual picks ordered list;
- manual search duration minutes;
- manual rationale per candidate;
- evidence collection duration minutes.

**Step 3: Test validation**

Run:

```bash
python -m pytest tests/test_schemas.py -q
```

Expected: pass.

### Task 2: Add blind comparison report output

**Objective:** Produce a report that compares manual ordering vs system ordering without relying on memory or vibes.

**Files:**
- Modify: `scripts/run_ranking_eval.py`
- Modify: `referral_eval/rerank.py`
- Create: `tests/test_cli.py` cases

**Step 1: Add CLI option**

Add:

```bash
--comparison-report outputs/reports/<job>.md
```

**Step 2: Report contents**

The report should include:
- job id/company/title;
- manual top contacts;
- system top contacts;
- overlap count;
- manual-only candidates;
- system-only candidates;
- warnings;
- blank fields for Manaal's post-run rating.

**Step 3: Verify**

Run:

```bash
python scripts/run_ranking_eval.py data/fixtures/synthetic/capgemini_ai_paris.json \
  --out outputs/rankings/capgemini.json \
  --scorecard outputs/scorecards/capgemini.csv \
  --comparison-report outputs/reports/capgemini.md
```

Expected: JSON, CSV, and Markdown report are written.

### Task 3: Add calibration notes schema

**Objective:** Capture why the ranker disagreed with Manaal without changing weights prematurely.

**Files:**
- Create: `referral_eval/calibration.py`
- Create: `tests/test_calibration.py`

**Step 1: Define allowed disagreement tags**

Use exactly:
- `bad_weight`
- `bad_bucket`
- `missing_evidence_extraction`
- `thin_source_evidence`
- `subjective_preference`

**Step 2: Validate calibration notes**

Each note should require:
- `job_id`;
- `candidate_id`;
- `tag`;
- `human_note`;
- `created_at`.

**Step 3: Do not auto-tune weights yet**

The code should store notes only. Weight changes require at least three real-job exercises.

### Task 4: Improve privacy-safe ranking trace

**Objective:** Make outputs useful for debugging while not leaking full candidate snippets by default.

**Files:**
- Modify: `scripts/run_ranking_eval.py`
- Modify: `referral_eval/schemas.py`
- Modify: `tests/test_cli.py`

**Step 1: Include evidence hashes in ranking JSON**

For each selected/rejected candidate, output:
- evidence ids;
- evidence hashes;
- short excerpts only if explicitly enabled later.

**Step 2: Keep raw snippets out of default outputs**

Default ranking JSON should not contain full evidence text.

**Step 3: Test prompt-injection fixture still stays data-only**

Run:

```bash
python -m pytest tests/test_templates.py tests/test_compliance.py tests/test_cli.py -q
```

Expected: pass.

### Task 5: Add Phase 1 runbook

**Objective:** Make Manaal's next three real-job tests repeatable.

**Files:**
- Create: `docs/field-test-runbook.md`

**Runbook sections:**
1. Choose job.
2. Manaal records manual baseline first.
3. Collect visible/user-provided candidate snippets.
4. Convert to `data/local/<job>.json`.
5. Run evaluator.
6. Fill post-run rating fields.
7. Tag disagreements.
8. Decide pass/fail for the job.

### Task 6: Run one end-to-end synthetic regression

**Objective:** Prove the new Phase 1 workflow does not break the current evaluator.

**Files:**
- No new files unless tests reveal issues.

**Command:**

```bash
python -m pytest -q
python scripts/run_ranking_eval.py data/fixtures/synthetic/capgemini_ai_paris.json \
  --out outputs/rankings/capgemini.json \
  --scorecard outputs/scorecards/capgemini.csv \
  --comparison-report outputs/reports/capgemini.md
```

Expected:
- tests pass;
- selected candidates are ranked;
- low-evidence recruiter remains rejected;
- prompt-injection text does not become a message claim;
- comparison report exists.

---

## Phase 1 Field-Test Protocol

For each of the next three jobs:

1. Record the job link/title/company/location.
2. Manaal runs manual search before seeing system output.
3. Record:
   - time spent;
   - contacts selected;
   - order;
   - rationale;
   - confidence.
4. Build the same candidate pool as fixture input.
5. Run the evaluator.
6. Blind-rate system picks vs manual picks.
7. Tag every disagreement.
8. Decide the job outcome:
   - ranking passed;
   - sourcing passed;
   - message safety passed.

Do not change ranking weights until all three jobs are complete unless there is a clear bug, not a subjective disagreement.

---

## Strategic Decision

The next phase is not a full product build. The next phase is a repeatable evidence lab.

The ranking win means the product has a real core. The risk has moved from "can judgment work?" to "can users collect enough good evidence quickly and safely?" Phase 1 should attack that risk directly.
