# OVO Resolve

Evidence-backed AI for recovering stalled creator-brand deals.

**OVO Hack 48 — Track 3: Rescue the Stalled Deal**

## Problem

Brand deals often stall because of unresolved approvals, creator decisions, communication restrictions, and unrealistic deadlines. Talent managers need to identify the underlying blocker and determine the appropriate next action.

## Solution

OVO Resolve analyzes synthetic brand emails and conversation threads, reconstructs the deal's current state, and recommends actionable recovery steps.

## Features

- Synthetic email file import and conversation analysis
- Live Adaption AI integration
- Hybrid rule-based and AI event extraction
- Source quotation and sender-authority verification
- Chronological deal-state reconstruction
- Creator authorization and disclosure controls
- Mathematical deadline feasibility analysis
- Prioritized cancellation and contact restrictions
- Interactive recovery dashboard
- Synthetic evaluation against a deterministic baseline

## Technology Stack

Python, FastAPI, Pydantic, Adaption AI, HTML, CSS, JavaScript.

## Installation

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Set your Adaption API key inside `.env`.

Start the application:

```powershell
python -m uvicorn app.main:app --port 8001
```

Open `http://127.0.0.1:8001`.

## Evaluation

```powershell
python -m unittest discover -v
python -m evaluation.run --rules-only
python -m evaluation.run
```

The completed local deterministic evaluation achieved 11/11 correct actions, 3/3 paired contrasts, and zero analysis failures.

The complete hybrid evaluation is designed around 17 self-authored synthetic cases. Completed reports are saved in the evaluation directory.

These development cases are not an official OVO Arena benchmark.

## Responsible AI

- Uses synthetic data rather than private conversations.
- Verifies AI-generated quotations against source messages.
- Respects creator disclosure authorization.
- Prioritizes explicit cancellations and communication holds.
- Does not invent missing scheduling durations.
- Does not automatically send emails or commit creators to deals.

Schedule calculations assume sequential activities measured in calendar hours. Human review remains necessary.

## Arena

The official starter-kit schema was unavailable. The `arena/answers.json` file contains actual agent predictions in a documented provisional format. Official scoring compatibility is unverified.

## AI disclosure

Adaption AI provides natural-language interpretation. ChatGPT assisted with planning, technical explanations, debugging, frontend design, and documentation.

## Future Work

RAG-powered policy guidance, persistent deal storage, expanded blocker detection, and authorized email-account synchronization.

## Author

Meet Shah — Solo project