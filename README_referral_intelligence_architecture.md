# Student Referral Intelligence Platform

**Version:** 0.1 technical planning draft  
**Date:** 2026-05-25  
**Initial market:** Students in France  
**Initial build mode:** Personal-use Chrome extension prototype, then friends beta  
**Long-term path:** LinkedIn-reviewed / LinkedIn-approved student-impact pilot  

---

## 0. Executive Summary

This project is a **student-first referral intelligence platform** that helps students turn job applications into high-quality professional networking conversations.

The product detects or imports a job application, understands the role and company, identifies the **5–10 most plausible people** a student should contact, explains why each person is relevant, drafts professional outreach, tracks relationship progress, and guides the student toward coffee chats, referrals, recruiter conversations, or interviews.

The core thesis:

> Students do not need mass outreach. They need intelligent, low-volume, job-aware networking.

The system is not designed as a generic sales automation product. It is designed as a **job-aware referral intelligence layer** optimized for students who lack existing professional networks.

The proposed implementation starts as a **local-first Chrome extension** for personal use and controlled beta testing. The long-term goal is to seek a **LinkedIn-approved integration path** through official APIs, product-policy review, rate limits, auditability, student-impact governance, and partnership support.

---

## 1. Product Definition

### 1.1 One-Sentence Description

A Chrome-extension and web-app system that turns every job application into a ranked, explainable, personalized networking plan for students.

### 1.2 Core User Story

> As a student applying to jobs in France, I want the tool to detect the jobs I applied to, find the best 5–10 people to contact for each job, explain why they are useful, generate professional messages, track accepts/replies, and guide me toward a coffee chat or referral.

### 1.3 Initial Target User

- Student or recent graduate in France.
- Applying to internships, apprenticeships, graduate roles, junior roles, or first full-time jobs.
- Uses LinkedIn Jobs for discovery and application tracking.
- Has limited professional network.
- Needs help identifying relevant employees, recruiters, alumni, and weak-tie contacts.

### 1.4 Initial Scope

The first build is for **personal use**, then for a small circle of friends.

Initial focus:

- France only.
- All roles supported, with better quality for structured roles such as software, AI/ML/data, business, finance, marketing, design, and operations.
- Per-job networking workflow, not generic networking.
- Chrome extension as the primary product surface.
- Local-first storage.
- Free/open-weight model strategy where possible.

---

## 2. Compliance and Platform-Governance Position

### 2.1 Strategic Principle

The durable version of this product should be built **with platform permission**, not against platform controls.

LinkedIn's public API documentation is organized by business lines such as Consumer, Compliance, Learning, Marketing, Sales, and Talent Solutions. Any scaled version that interacts deeply with LinkedIn data or actions should be routed through a LinkedIn-reviewed / LinkedIn-approved pathway rather than unauthorized automation.

Reference: LinkedIn API Overview — https://learn.microsoft.com/en-us/linkedin/

### 2.2 Explicitly EXCLUDED Techniques

This technical plan does **not** include:

- stealth automation;
- anti-detection or fingerprint-evasion systems;
- cookie extraction;
- session-token extraction;
- credential capture;
- CAPTCHA bypass;
- rate-limit bypass;
- proxy rotation to evade enforcement;
- fake accounts;
- private LinkedIn endpoint abuse;
- reverse-engineering private APIs;
- hidden background automation;
- centralized resale or redistribution of LinkedIn-derived profile data.

Strict v1 exclusions:

- auto-send;
- auto-connect;
- hidden background scraping;
- cookie extraction;
- bypassing LinkedIn controls;
- shared scraped-profile database;
- bulk campaigns;
- CRM dashboard.


### 2.3 Acceptable Engineering Boundary for Prototype

For the personal prototype and friends beta, the allowed architecture is:

- Chrome extension running in the user's own browser.
- User already logged in normally.
- Local storage of user-owned workflow data.
- Clear UI disclosure of what is captured and saved.
- No attempts to bypass LinkedIn restrictions.
- No shared scraped-profile database.
- No sale of profile data.
- Low-volume, job-specific usage.

### 2.4 LinkedIn Partnership Goal

The long-term ask to LinkedIn:

> Help us define a compliant student-impact pilot that improves student employability through low-volume, high-quality professional networking after job applications.

Potential LinkedIn review areas:

- LinkedIn Jobs integration.
- LinkedIn Talent Solutions.
- student employability and education partnerships.
- Consumer-profile APIs where permitted.
- Apply with LinkedIn / Apply Connect style workflows.
- messaging UX review, if LinkedIn permits any governed send path.
- safety, abuse prevention, and audit requirements.

---

## 3. Problem Statement

Students often apply to many jobs but do not know whom to contact afterward.

They struggle with:

- identifying relevant people at the company;
- knowing whether to message recruiters, employees, alumni, or hiring managers;
- avoiding generic outreach;
- writing short, credible messages;
- following up correctly;
- asking for coffee chats without sounding transactional;
- knowing when a referral ask is appropriate;
- tracking networking progress per application.

Existing tools fall into two categories:

1. **Sales automation tools**: strong automation, weak student/job-referral intelligence.
2. **Career trackers**: safer and student-oriented, but usually weak on intelligent target discovery and relationship strategy.

This project fills the gap:

> A student-first, job-aware referral intelligence system.

---

## 4. Product Thesis

### 4.1 Core Differentiation

The product does not optimize for outreach volume.

It optimizes for:

- relevance;
- trust;
- explainability;
- relationship quality;
- student credibility;
- coffee-chat conversion;
- referral readiness;
- interview opportunity creation.

### 4.2 Primary Product Loop

```txt
Job application detected/imported
  -> job context extracted
  -> candidate buckets generated
  -> candidate pool collected from approved/user-visible sources
  -> candidates scored and reranked
  -> top 5–10 selected
  -> personalized outreach generated
  -> outreach status tracked
  -> reply classified
  -> next step recommended
  -> coffee chat/referral outcome recorded
  -> scoring model improved from outcomes
```

### 4.3 North-Star Metric

The MVP success metric:

> One real coffee-chat opportunity generated from one applied job.

Secondary metrics:

- accepted connection rate;
- first-reply rate;
- positive-reply rate;
- coffee-chat conversion;
- referral conversion;
- interview conversion;
- user time saved per job application.

---

## 5. High-Level Architecture

```txt
+---------------------------------------------------------------+
|                        Chrome Extension                        |
|                                                               |
|  +--------------------+       +-----------------------------+  |
|  | Content Scripts    |       | Extension UI                |  |
|  |--------------------|       |-----------------------------|  |
|  | Job detector       |       | Popup dashboard             |  |
|  | Applied-state read |       | Sidebar overlay             |  |
|  | Profile parser     |       | Job detail view             |  |
|  | Search result read |       | Candidate board             |  |
|  | Sidebar injector   |       | Outreach queue              |  |
|  +--------------------+       +-----------------------------+  |
|                                                               |
|  +--------------------+       +-----------------------------+  |
|  | Local Data Layer   |       | Intelligence Layer          |  |
|  |--------------------|       |-----------------------------|  |
|  | IndexedDB / Dexie  |       | Job parser                  |  |
|  | chrome.storage     |       | Bucket generator            |  |
|  | local event log    |       | Candidate scorer            |  |
|  +--------------------+       | Diversity reranker          |  |
|                               | Message generator           |  |
|                               | Reply coach                 |  |
|                               +-----------------------------+  |
+---------------------------------------------------------------+

Optional future cloud layer:

+---------------------------------------------------------------+
|                  Authorized Cloud / Partner Layer              |
|                                                               |
|  Supabase Auth + Postgres                                     |
|  Cloudflare Workers                                           |
|  AI model gateway                                             |
|  Stripe payments / donations                                  |
|  Analytics and abuse monitoring                               |
|  LinkedIn-approved API integrations, if granted                |
+---------------------------------------------------------------+
```

---

## 6. Extension Architecture

### 6.1 Framework Choice

Recommended V1 stack:

| Layer | Selection |
|---|---|
| Extension framework | Plasmo |
| Language | TypeScript |
| UI | React + Tailwind + shadcn/ui |
| Local DB | IndexedDB via Dexie |
| Extension storage | chrome.storage |
| State management | Zustand |
| Validation | Zod |
| Tests | Vitest + Playwright |
| Build target | Chrome Manifest V3 |

Plasmo is designed to reduce browser-extension configuration overhead and is suitable for React/TypeScript extension development.

Reference: Plasmo Framework — https://docs.plasmo.com/framework

Chrome extension architecture uses:

- service workers for extension background logic;
- content scripts for interacting with web pages;
- chrome.storage for extension-specific state.

References:

- Chrome extension service workers — https://developer.chrome.com/docs/extensions/develop/concepts/service-workers
- Chrome content scripts — https://developer.chrome.com/docs/extensions/develop/concepts/content-scripts
- Chrome storage API — https://developer.chrome.com/docs/extensions/reference/api/storage

### 6.2 Main Extension Components

```txt
src/
  background/
    serviceWorker.ts
    queueManager.ts
    notificationManager.ts

  contents/
    linkedinJobDetector.tsx
    linkedinSidebar.tsx
    profileCapture.tsx
    searchResultCapture.tsx

  popup/
    App.tsx
    JobList.tsx
    CandidateSummary.tsx

  options/
    Settings.tsx

  db/
    schema.ts
    repositories/
      jobsRepository.ts
      candidatesRepository.ts
      messagesRepository.ts
      eventsRepository.ts

  lib/
    jobParser.ts
    bucketGenerator.ts
    searchQueryGenerator.ts
    candidateParser.ts
    candidateScoring.ts
    diversityReranker.ts
    roleTaxonomy.ts
    schoolMatcher.ts
    messageGenerator.ts
    messageValidator.ts
    replyClassifier.ts
    outreachStateMachine.ts
    modelRouter.ts

  types/
    index.ts

  tests/
    candidateScoring.test.ts
    diversityReranker.test.ts
    messageValidator.test.ts
    bucketGenerator.test.ts
```

---

## 7. Job Application Detection

### 7.1 Goal

Detect jobs the student has already applied to or explicitly marks as applied.

### 7.2 Supported Job Sources

| Source | Handling |
|---|---|
| LinkedIn Easy Apply | Detect visible applied state where available |
| External application via LinkedIn | Detect visible LinkedIn prompt/status when available; allow manual confirmation |
| Manual job input | User pastes job URL/text if detection fails |
| Future integrations | Gmail/calendar/job tracker imports, if approved by user |

### 7.3 Detection Philosophy

The extension should rely on:

- user-visible page content;
- visible buttons/status text;
- user confirmation when uncertain;
- local saved state.

The extension should not rely on:

- private LinkedIn API calls;
- hidden GraphQL/REST endpoints;
- cookies or session-token extraction;
- internal endpoint replay.

### 7.4 Job Data Schema

```ts
type JobApplicationSource =
  | "linkedin_easy_apply"
  | "linkedin_external_apply"
  | "manual";

export type Job = {
  id: string;
  source: JobApplicationSource;
  linkedinJobUrl?: string;
  externalApplyUrl?: string;

  company: string;
  title: string;
  location?: string;
  descriptionText?: string;

  appliedStatus:
    | "detected_applied"
    | "user_confirmed_applied"
    | "unknown";

  detectedAt: string;
  updatedAt: string;

  networkingStatus:
    | "not_started"
    | "targets_discovered"
    | "outreach_started"
    | "conversation_started"
    | "coffee_chat_booked"
    | "referral_possible"
    | "closed";

  extractedSkills: string[];
  seniorityGuess?: "intern" | "junior" | "mid" | "senior" | "unknown";
  roleFamily?: string;
  teamGuess?: string;
};
```

---

## 8. Candidate Discovery System

### 8.1 Design Principle

The product should not collect random people. It should generate a **small, high-quality candidate pool** for every job application.

Target candidate pool:

- 30–80 plausible candidates per job;
- 10–15 shortlisted contacts;
- final user-visible recommended set: 5–10 highest-quality contacts.

### 8.2 Candidate Buckets

Target contact allocation:

| Bucket | Target Count | Why It Matters |
|---|---:|---|
| Recruiters / Talent Acquisition | 2 | Can route application and clarify hiring process |
| Same-role employees | 3 | Can explain team expectations and technical fit |
| Same-school alumni | 2 | Strong affinity and trust signal |
| Recent joiner | 1 | Understands current process and onboarding |
| Possible hiring manager | 1 | High leverage if evidence is strong |
| Mutual-connection bridge | 1 | Warm path / trust transfer |
| Backup contacts | 0–5 | Used if primary buckets lack quality |

### 8.3 Candidate Sources

V1 personal-use source types:

| Source | Usage |
|---|---|
| User-visible LinkedIn job/profile/search pages | Save visible candidate information |
| Manual candidate add | User pastes profile text or URL |
| Search-engine result snippets | Candidate discovery from public snippets |
| Company website | Team pages, recruiting pages, employee bios |
| GitHub | Technical role relevance for engineering candidates |
| Alumni pages | Affinity signals where available |
| User-provided connection export | Optional warm/mutual connection hints |

Future partner-mode source types:

- LinkedIn-approved profile/search APIs;
- LinkedIn Jobs application context APIs, if approved;
- LinkedIn Talent Solutions APIs, if applicable;
- university/career-center approved datasets.

### 8.4 Candidate Record

```ts
export type CandidateBucket =
  | "recruiter"
  | "same_role_employee"
  | "same_school_alumni"
  | "recent_joiner"
  | "possible_hiring_manager"
  | "mutual_connection_bridge"
  | "backup";

export type Candidate = {
  id: string;
  jobId: string;

  name: string;
  linkedinUrl?: string;
  headline?: string;
  currentTitle?: string;
  currentCompany?: string;
  location?: string;

  schools: string[];
  previousCompanies: string[];
  skills: string[];
  languages?: string[];

  source:
    | "user_visible_linkedin_page"
    | "manual"
    | "search_result"
    | "company_site"
    | "github"
    | "alumni_source"
    | "user_connection_export";

  matchedBuckets: CandidateBucket[];
  visibleEvidence: string[];

  scores: CandidateScores;
  outreachAngle?: string;

  status:
    | "discovered"
    | "ranked"
    | "queued"
    | "invite_ready"
    | "invite_sent"
    | "accepted"
    | "first_message_sent"
    | "replied"
    | "coffee_chat_proposed"
    | "coffee_chat_booked"
    | "referral_ready"
    | "referral_asked"
    | "referred"
    | "closed";

  createdAt: string;
  updatedAt: string;
};
```

---

## 9. Search Query Generation

### 9.1 Purpose

For each job, generate targeted candidate-discovery searches.

Example input:

```txt
Company: Mistral AI
Role: AI Engineer
Location: Paris
User school: EPITA
User skills: Python, PyTorch, LLMs, RAG
```

Generated searches:

```txt
Mistral AI Talent Acquisition Paris
Mistral AI Recruiter Paris
Mistral AI Machine Learning Engineer Paris
Mistral AI AI Engineer Paris
Mistral AI Research Engineer Paris
Mistral AI EPITA
Mistral AI recently joined
Mistral AI hiring AI Engineer Paris
Mistral AI Engineering Manager Paris
Mistral AI LLM Engineer Paris
```

### 9.2 Query Object

```ts
export type CandidateSearchQuery = {
  id: string;
  jobId: string;
  bucket: CandidateBucket;
  query: string;
  priority: number;
  generatedFrom: string[];
};
```

### 9.3 Search Strategy

Search generation should be deterministic first:

```txt
company + recruiter terms + location
company + target role aliases + location
company + school names
company + recent joiner terms
company + hiring keywords
company + manager/lead title aliases
company + user skill keywords
```

LLMs should be used only to improve query phrasing and role aliases, not to invent unsupported facts.

---

## 10. Candidate Scoring System

### 10.1 Scoring Overview

Each candidate receives four sub-scores:

```txt
Final Score =
  0.35 × Relevance
+ 0.30 × Affinity
+ 0.20 × ResponseLikelihood
+ 0.15 × ReferralPower
```

### 10.2 Score Object

```ts
export type CandidateScores = {
  relevance: number;
  affinity: number;
  responseLikelihood: number;
  referralPower: number;
  finalScore: number;
  confidence: number;
  reasons: string[];
  penalties: string[];
};
```

### 10.3 Relevance Score

Measures how close the candidate is to the target role and company.

| Signal | Points |
|---|---:|
| Works at target company | +25 |
| Same city / likely office | +10 |
| Same role family | +20 |
| Same team keywords | +15 |
| Recruiter / TA at company | +20 |
| Hiring-related activity | +20 |
| Weak or ambiguous company match | -15 |
| No visible role relevance | -25 |

### 10.4 Affinity Score

Measures whether the student has a credible bridge.

| Signal | Points |
|---|---:|
| Same school | +25 |
| Same previous company | +15 |
| Same country/language/community | +10 |
| Mutual connection signal | +20 |
| Same technical domain | +15 |
| Alumni but unrelated role | +8 |
| No affinity bridge | 0 |

### 10.5 Response-Likelihood Score

Measures whether the person is likely to respond.

| Signal | Points |
|---|---:|
| Recent joiner | +10 |
| Junior/mid-level employee | +10 |
| Active LinkedIn/user-visible poster | +10 |
| Alumni | +15 |
| Recruiter | +10 |
| Very senior executive | -15 |
| No visible activity | -5 |

### 10.6 Referral-Power Score

Measures whether the person can realistically help.

| Signal | Points |
|---|---:|
| Recruiter / TA | +20 |
| Same-team or same-role employee | +20 |
| Possible hiring manager | +25 |
| Senior IC / team lead | +15 |
| Ex-employee | +5 |
| Student/intern with low influence | +5, but may still score high for advice |

### 10.7 Confidence Score

Confidence should represent evidence quality.

```txt
High confidence:
- clear company match
- clear role match
- profile text supports bucket
- school/company/location evidence available

Low confidence:
- only name/title snippet available
- ambiguous company
- outdated profile
- inferred title without strong evidence
```

A low-confidence candidate should not be auto-ranked high without user review.

---

## 11. Diversity Reranking

### 11.1 Why Diversity Reranking Is Required

Pure score sorting may produce 10 recruiters or 10 engineers. That is not a good networking strategy.

The final set should be balanced across contact types.

### 11.2 Reranking Rules

```txt
Max 3 recruiters
Max 4 same-role employees
At least 1 affinity-based contact if available
At least 1 recruiter if available
At least 1 recent/junior employee if available
At least 1 high-referral-power contact if available
Avoid over-selecting executives
Avoid low-evidence candidates
Prefer candidates with clear outreach angles
```

### 11.3 Output

```ts
export type RankedCandidateSet = {
  jobId: string;
  selectedCandidateIds: string[];
  bucketCoverage: Record<CandidateBucket, number>;
  averageScore: number;
  averageConfidence: number;
  fallbackUsed: boolean;
  warnings: string[];
};
```

---

## 12. Outreach Strategy Engine

### 12.1 Principle

Messages must be short, specific, truthful, and low-friction.

The product should not ask for a referral immediately unless the recipient is a recruiter or the relationship context strongly supports it.

### 12.2 Message Types

| Message Type | Timing | Purpose |
|---|---|---|
| Connection note | Before connection | Establish relevant reason to connect |
| First follow-up | After acceptance | Start conversation |
| Coffee-chat ask | After positive response or acceptance | Ask for short conversation |
| Referral-readiness message | After trust/context | Prepare for referral ask |
| Referral ask | Only when appropriate | Ask if they would be comfortable referring |
| Thank-you note | After help | Maintain relationship |

### 12.3 Outreach Message Schema

```ts
export type OutreachMessage = {
  id: string;
  jobId: string;
  candidateId: string;

  type:
    | "connection_note"
    | "first_followup"
    | "coffee_chat_ask"
    | "referral_soft_ask"
    | "referral_direct_ask"
    | "thank_you";

  text: string;
  evidenceUsed: string[];
  generatedBy: "template" | "model" | "template_plus_model";
  qualityScore: number;
  warnings: string[];
  createdAt: string;
};
```

### 12.4 Message Quality Gates

Every message must pass validation:

| Gate | Rule |
|---|---|
| Specificity | Must mention job, company, role, school, skill, city, or another real signal |
| Truthfulness | Must not invent facts or fake familiarity |
| Brevity | Connection note should stay concise |
| Low friction | One clear ask only |
| No desperation | Avoid begging or overexplaining |
| No mass-message smell | Must include candidate-specific angle |
| Referral timing | No premature referral ask |
| Professional tone | Student-like, respectful, direct |

### 12.5 Example Message Logic

For same-school same-role employee:

```txt
Angle:
Same school + target job + ask for advice, not referral.

Connection note:
Hi [Name], I’m applying for [Role] at [Company] in [City] and noticed we both studied at [School]. I’d be grateful to connect and follow your work around [role/domain].
```

For recruiter:

```txt
Angle:
Applied to role + concise fit + routing question.

Connection note:
Hi [Name], I recently applied for the [Role] position at [Company] in [City]. My background is in [top 1–2 relevant skills]. I’d be grateful to connect in case you’re involved with this hiring process.
```

---

## 13. Relationship State Machine

### 13.1 State Flow

```txt
JOB_APPLIED
  -> TARGETS_DISCOVERED
  -> TARGETS_RANKED
  -> OUTREACH_DRAFTED
  -> INVITE_READY
  -> INVITE_SENT
  -> ACCEPTED
  -> FIRST_MESSAGE_SENT
  -> REPLIED
  -> COFFEE_CHAT_PROPOSED
  -> COFFEE_CHAT_BOOKED
  -> REFERRAL_READY
  -> REFERRAL_ASKED
  -> REFERRED
  -> CLOSED
```

### 13.2 Interaction Event Schema

```ts
export type InteractionEvent = {
  id: string;
  jobId: string;
  candidateId: string;

  type:
    | "candidate_discovered"
    | "candidate_ranked"
    | "invite_queued"
    | "invite_sent"
    | "invite_accepted"
    | "message_sent"
    | "reply_received"
    | "coffee_chat_proposed"
    | "coffee_chat_booked"
    | "referral_ready"
    | "referral_asked"
    | "referral_received"
    | "closed";

  timestamp: string;
  metadata?: Record<string, unknown>;
};
```

### 13.3 Referral Readiness Logic

A candidate becomes referral-ready only when:

- they accepted the connection;
- they replied positively or engaged constructively;
- the student provided role/resume context;
- the ask would not be abrupt;
- the system has enough evidence that the candidate can plausibly help.

Referral readiness should be a score, not a binary:

```txt
ReferralReadiness =
  conversationQuality
+ relationshipWarmth
+ roleRelevance
+ helperPower
- prematureAskPenalty
- lowContextPenalty
```

---

## 14. AI Orchestration Architecture

### 14.1 Core Principle

Do not rely on a single large model to make all decisions.

The system should use:

- deterministic rules;
- typed schemas;
- role taxonomies;
- lightweight models;
- validation gates;
- outcome feedback.

### 14.2 Model Router

```txt
Input task
  -> classify task type
  -> prefer deterministic/rule path
  -> small model if extraction/classification needed
  -> medium model for message generation/coaching
  -> validator checks output
  -> store structured result
```

### 14.3 Task-to-Model Routing

| Task | Preferred Method | Model Need |
|---|---|---|
| Job parsing | LLM + Zod schema | small/medium model |
| Skill extraction | taxonomy + embeddings | small model optional |
| Role-family classification | taxonomy first | small model fallback |
| Candidate scoring | deterministic | no LLM |
| Candidate explanation | structured template + LLM polish | medium model |
| Message generation | template + LLM rewrite | medium model |
| Message validation | rules + judge model | small model |
| Reply classification | rules + small model | small model |
| Next-step coaching | state machine + LLM explanation | medium model |

### 14.4 Model Selection Strategy

Recommended ranking for early experiments:

| Rank | Model Family | Role in System | Why |
|---:|---|---|---|
| 1 | Qwen3 / Qwen3.6 family | Primary orchestration, drafting, reply coaching | Strong open-weight ecosystem, broad model sizes, good coding/reasoning orientation |
| 2 | Gemma family | Extraction, classification, validation, on-device/low-cost experiments | Google open-model family designed for lightweight deployment |
| 3 | Llama 4 Scout/Maverick | Long-context or multimodal experiments where hardware allows | Strong open-weight ecosystem, but license/deployment must be reviewed |

References:

- Qwen3 GitHub — https://github.com/QwenLM/Qwen3
- Qwen3.6 GitHub — https://github.com/QwenLM/Qwen3.6
- Gemma docs — https://ai.google.dev/gemma/docs
- Llama 4 on Hugging Face — https://huggingface.co/meta-llama/Llama-4-Maverick-17B-128E-Instruct

### 14.5 Local vs Hosted Model Strategy

V1:

- Use model abstraction only.
- Allow bring-your-own provider key.
- Support local model server later, e.g. Ollama/LM Studio/vLLM.
- Default to no expensive backend inference.

V2:

- Add cloud model gateway with quota controls.
- Add cheap model routing.
- Use paid inference only for paid users or fallback.

---

## 15. Local-First Data Architecture

### 15.1 Why Local-First

The V1 prototype should store data locally because it:

- reduces server costs;
- reduces compliance risk;
- avoids a central profile database;
- speeds up personal experimentation;
- makes deletion/export simpler;
- makes the product easier to defend as a student-owned tool.

### 15.2 Local Database Tables

```txt
jobs
candidates
candidate_scores
messages
interaction_events
settings
model_outputs
```

### 15.3 Dexie Schema Sketch

```ts
import Dexie, { Table } from "dexie";

export class ReferralDb extends Dexie {
  jobs!: Table<Job, string>;
  candidates!: Table<Candidate, string>;
  messages!: Table<OutreachMessage, string>;
  events!: Table<InteractionEvent, string>;
  settings!: Table<UserSettings, string>;

  constructor() {
    super("ReferralIntelligenceDb");
    this.version(1).stores({
      jobs: "id, company, title, location, appliedStatus, networkingStatus, detectedAt",
      candidates: "id, jobId, name, currentCompany, currentTitle, status, updatedAt",
      messages: "id, jobId, candidateId, type, createdAt",
      events: "id, jobId, candidateId, type, timestamp",
      settings: "id"
    });
  }
}
```

---

## 16. Future Cloud Architecture

### 16.1 When to Add Cloud

Do not add cloud in V1 unless required.

Add cloud when:

- friends beta needs sync across machines;
- users need backup/export;
- paid plan launches;
- donations launch;
- institutional pilots require reporting;
- LinkedIn-approved integration requires server-side OAuth/API handling.

### 16.2 Recommended Cloud Stack

| Layer | Selection |
|---|---|
| Auth | Supabase Auth |
| Database | Supabase Postgres |
| Edge functions | Cloudflare Workers |
| Model gateway | LiteLLM or custom API router |
| Payments | Stripe |
| Donations | Stripe / GitHub Sponsors / Buy Me a Coffee |
| Analytics | PostHog |
| Error tracking | Sentry |
| Hosting | Vercel / Cloudflare Pages |

Supabase has a free plan for starting and paid plans for scaling; Cloudflare Workers has free and paid tiers suitable for lightweight edge functions.

References:

- Supabase pricing — https://supabase.com/pricing
- Cloudflare Workers pricing — https://developers.cloudflare.com/workers/platform/pricing/

### 16.3 Cloud Data Policy

Cloud should not store unnecessary profile mirrors.

Cloud may store:

- user account data;
- job records;
- candidate metadata;
- score outputs;
- outreach status;
- message drafts;
- usage quotas;
- anonymized product analytics.

Cloud should avoid:

- raw profile archives;
- cookies;
- LinkedIn session data;
- unbounded contact databases;
- sensitive personal data;
- scraped data resale.

---

## 17. Privacy, Safety, and Abuse Prevention

### 17.1 User Data Controls

Users must be able to:

- see stored jobs;
- see stored candidates;
- delete individual candidates;
- delete a whole job workspace;
- export local data;
- disable capture;
- pause all outreach workflows;
- clear all local storage.

### 17.2 Recipient Safety

The product should prevent low-quality outreach:

- hard cap per job;
- no company-wide blast;
- no generic mass messages;
- no duplicate messages;
- no follow-up after rejection;
- no follow-up after explicit no-response threshold;
- no fabricated personalization;
- no automatic referral ask as first message;
- no sales/prospecting use case.

### 17.3 Abuse Prevention Rules

```txt
Max contacts per job: 10–15
Max recommended send actions per day during prototype: 10
Max contacts at same company per day: 5
Stop after recipient replies
Stop after negative response
Require user review for sensitive messages
Require visible evidence for personalization
Block campaign creation not tied to a job application
```

### 17.4 Product Misuse Blocking

The product should block or discourage:

- B2B sales prospecting;
- recruiter sourcing at scale;
- spam outreach;
- fake student identities;
- harassment;
- repeated messages to same person;
- use by agencies for lead generation.

---

## 18. Authorized LinkedIn Pilot Design

### 18.1 Pilot Goal

Run a supervised student-impact pilot with LinkedIn input.

Goal:

> Help students in France generate high-quality professional conversations after applying to jobs, without enabling spam or platform abuse.

### 18.2 Pilot Scope

| Parameter | Initial Pilot |
|---|---|
| Geography | France |
| Users | 50–200 students |
| User type | Students/recent graduates |
| Duration | 6–8 weeks |
| Jobs | Internships, apprenticeships, junior roles |
| Contact recommendation cap | 5–10 recommended contacts/job |
| Outreach mode | LinkedIn-approved flow or user-confirmed send |
| Data storage | Local-first or LinkedIn-approved cloud architecture |
| Outcome metric | coffee chats, replies, referrals, interviews |

### 18.3 LinkedIn Partnership Ask

Ask LinkedIn for:

1. product-policy review;
2. API/partnership guidance;
3. permission boundaries;
4. rate-limit and governance requirements;
5. approved data access path;
6. approved messaging/sending path, if any;
7. safety review;
8. pilot cohort support;
9. feedback from Jobs/Talent/Product teams.

### 18.4 Why LinkedIn Should Care

The concept supports LinkedIn's mission by:

- helping students create professional opportunities;
- increasing meaningful networking;
- reducing low-quality cold outreach through better relevance;
- improving the value of LinkedIn Jobs;
- supporting student employability;
- encouraging authentic weak-tie connection formation.

---

## 19. Business Model

### 19.1 Product Philosophy

Students should have a free, useful version.

The paid tier should support infrastructure costs, not block basic access.

### 19.2 Free Tier

Suggested free tier:

| Limit | Value |
|---|---:|
| Jobs/month | 50 |
| Contacts/job | 10–15 |
| Basic scoring | included |
| Basic message generation | included, quota-limited |
| Local tracking | included |
| Cloud sync | not included initially |

### 19.3 Paid Tier

Student Plus:

| Field | Value |
|---|---:|
| Price | €14.99/month |
| Audience | serious active job seekers |
| Features | higher quotas, better models, cloud sync, reminders, advanced analytics, exports |

### 19.4 Donation Layer

Later options:

- sponsor a student;
- pay-it-forward credits;
- university sponsorship;
- GitHub Sponsors;
- Stripe donation link;
- career-center partnerships.

---

## 20. Engineering Roadmap

## 20.1 One-Week Prototype Plan

### Day 1 — Extension Foundation

Build:

- Plasmo project;
- React popup;
- LinkedIn sidebar injection;
- Dexie schema;
- settings page;
- local test data.

Deliverable:

```txt
Extension installs, opens on LinkedIn, and shows a local dashboard/sidebar.
```

### Day 2 — Applied Job Detection

Build:

- visible job-page parser;
- applied-state detector from visible UI;
- manual fallback;
- job save flow;
- job dashboard.

Deliverable:

```txt
Extension captures applied jobs or lets user mark jobs as applied.
```

### Day 3 — Candidate Discovery Framework

Build:

- candidate bucket generator;
- search query generator;
- manual/profile capture flow;
- candidate parser from visible profile/search-result content;
- deduplication.

Deliverable:

```txt
For one job, the system generates target buckets and saves candidate cards.
```

### Day 4 — Scoring + Reranking

Build:

- role taxonomy;
- school matcher;
- company matcher;
- recruiter/manager classifier;
- four-score engine;
- confidence scoring;
- diversity reranker.

Deliverable:

```txt
For one job, the system returns ranked targets with explanations.
```

### Day 5 — Message Generation + Validation

Build:

- connection note generator;
- first follow-up generator;
- coffee-chat ask generator;
- referral-readiness logic;
- message validator.

Deliverable:

```txt
Every recommended contact receives a specific outreach angle and validated message.
```

### Day 6 — Relationship Workflow

Build:

- outreach queue;
- state machine;
- event log;
- manual status override;
- pause controls;
- next-action recommendation.

Deliverable:

```txt
A job can move through applied -> targets ranked -> outreach drafted -> reply tracking.
```

### Day 7 — Personal Field Test

Run:

- test on 3–5 applied jobs;
- collect 30–80 candidates/job;
- shortlist 10–15 contacts/job;
- send/track initial networking attempts according to allowed workflow;
- tune scoring and prompts.

Success condition:

```txt
At least one useful reply or coffee-chat opportunity.
```

---

## 21. Testing Strategy

### 21.1 Unit Tests

Test:

- job parsing;
- role taxonomy matching;
- school matching;
- candidate scoring;
- diversity reranking;
- message validation;
- state transitions.

### 21.2 Integration Tests

Test:

- content script -> parser -> DB save;
- candidate capture -> score -> rank;
- message generation -> validation -> save;
- event log -> state machine updates.

### 21.3 Manual QA

Test on:

- LinkedIn job page;
- LinkedIn applied job state;
- external apply job;
- profile page;
- search result page;
- manually pasted job;
- manually pasted candidate.

### 21.4 Safety Tests

Validate:

- no credential capture;
- no cookie access;
- no hidden endpoint calls;
- no background scraping outside current page;
- local delete works;
- pause all workflow works;
- message validator blocks spammy/fake messages.

---

## 22. Observability and Metrics

### 22.1 Local Metrics

During V1, store locally:

- jobs processed;
- candidates captured;
- candidates ranked;
- messages generated;
- messages rejected by validator;
- invites marked sent;
- accepts recorded;
- replies recorded;
- coffee chats proposed/booked;
- referrals asked/received.

### 22.2 Future Cloud Metrics

Aggregate only privacy-preserving metrics:

- average candidate score;
- bucket coverage;
- acceptance/reply rates;
- coffee-chat conversion;
- referral conversion;
- model usage/cost;
- free vs paid usage;
- abuse signals.

---

## 23. Key Risks

| Risk | Severity | Mitigation |
|---|---:|---|
| Platform policy risk | High | Seek LinkedIn-approved path; avoid evasion; local-first prototype |
| User account risk | High | User-visible workflow, low volume, transparent controls |
| Poor targeting quality | Medium | scoring + evidence + feedback loop |
| Generic AI messages | Medium | templates + validators + evidence gates |
| Student low willingness to pay | Medium-high | free tier + €14.99 Plus + donations + institutional path |
| Server cost | Medium | local-first, open models, strict quotas |
| Compliance burden | Medium-high | data minimization, local storage, delete/export controls |
| Product misuse | Medium-high | job-tied workflow, caps, misuse blocking |

---

## 24. Success Criteria

### 24.1 Personal Prototype Success

- 3–5 jobs detected/imported.
- 30+ candidate records per job.
- 10–15 ranked targets per job.
- outreach messages generated and validated.
- at least one useful reply or coffee chat.

### 24.2 Friends Beta Success

- 10–20 students onboarded.
- at least 100 jobs processed.
- at least 1,000 candidates scored.
- measurable connection acceptance rate.
- measurable reply rate.
- at least 5 coffee-chat outcomes.
- qualitative feedback that the system finds better people than users find manually.

### 24.3 Partnership Pilot Success

- LinkedIn policy/product review completed.
- approved integration constraints documented.
- 50–200 student pilot.
- abuse reports near zero.
- clear improvement in student networking outcomes.

---

## 25. Initial Build Prompts

### 25.1 Claude Code Prompt

```txt
Create a Chrome extension using Plasmo, React, TypeScript, Tailwind, Dexie, Zustand, Zod, and Vitest.

Product:
A local-first LinkedIn job referral networking assistant for students in France.

V1 goals:
- Detect LinkedIn job pages from user-visible DOM content.
- Detect visible applied-job state where available.
- Allow manual mark-as-applied fallback.
- Save applied jobs locally.
- Generate target networking buckets per job.
- Generate candidate search queries.
- Capture candidate profiles from user-visible pages or manual input.
- Score candidates with deterministic relevance, affinity, response-likelihood, and referral-power scores.
- Select 10–15 candidates per job using diversity reranking.
- Generate evidence-based outreach messages.
- Validate messages for truthfulness, specificity, brevity, and referral timing.
- Track outreach state locally.
-  cookie extraction.
- session-token access.
- credential handling.
- private endpoint calls.
-  anti-detection or evasion logic.
- proxy rotation.
-  CAPTCHA bypass.
- centralized profile database.

Implement:
- src/db/schema.ts
- src/types/index.ts
- src/lib/jobParser.ts
- src/lib/bucketGenerator.ts
- src/lib/searchQueryGenerator.ts
- src/lib/candidateParser.ts
- src/lib/candidateScoring.ts
- src/lib/diversityReranker.ts
- src/lib/messageGenerator.ts
- src/lib/messageValidator.ts
- src/lib/outreachStateMachine.ts
- src/contents/linkedinJobDetector.tsx
- src/contents/linkedinSidebar.tsx
- src/popup/App.tsx
- src/options/Settings.tsx

Add tests for scoring, reranking, bucket allocation, message validation, and state transitions.
```

### 25.2 Codex Review Prompt

```txt
Review this Chrome extension repository as a senior full-stack engineer, AI engineer.
- TypeScript correctness
- extension architecture
- local-first data handling
- privacy risks
- scoring quality
- test coverage
- maintainability
- failure modes
- UX gaps
- abuse-prevention controls

ADD stealth, anti-detection, cookie extraction, private endpoint abuse, CAPTCHA bypass, proxy rotation, or evasion logic.

```

---

## 26. Open Questions for LinkedIn Discussion

1. Which LinkedIn team should review a student referral-intelligence pilot?
2. Is LinkedIn Jobs or Talent Solutions the right integration path?
3. Can applied-job context be made available through an approved API or pilot mechanism?
4. Can LinkedIn provide a governed way to recommend relevant people after application?
5. Can LinkedIn support a low-volume student networking flow with built-in abuse prevention?
6. What data cannot be stored externally?
7. What message-generation or message-sending boundaries would LinkedIn require?
8. What audit logs would LinkedIn want?
9. Can the product be tested with a small France student cohort?
10. Would LinkedIn prefer this as an external approved integration or an internal LinkedIn Jobs feature?

---

## 27. Final Architecture Principle

The product should be built around this:

```txt
Job-aware referral intelligence
+ explainable candidate ranking
+ high-quality relationship strategy
+ local-first privacy
+ low-volume professional outreach
+ LinkedIn-approved integration path
```

Not this:

```txt
hidden scraper
+ stealth automation
+ private endpoint abuse
+ session extraction
+ bypass systems
```

The first version is durable, fundable, and credible in a LinkedIn partnership conversation.

The second version is fragile, unsafe, and unsuitable for a serious student-impact product.

---

## 28. Appendix: README Summary for Reviewers

This project is a local-first Chrome extension and future platform that helps students in France turn job applications into professional networking opportunities. It detects/imports applied jobs, generates candidate buckets, ranks the best people to contact using relevance/affinity/response/referral scores, drafts evidence-based messages, tracks relationship progress, and optimizes for coffee chats and referrals.

The product should begin as a personal prototype, then a friends beta, then a LinkedIn-reviewed pilot. The technical plan explicitly excludes stealth, anti-detection, cookie extraction, private endpoint abuse, and bypass logic. The intended long-term version should be developed through authorized LinkedIn APIs, product-policy review, rate limits, student-impact governance, and safety controls.
