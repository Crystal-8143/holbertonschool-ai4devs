# System Architecture — FeedbackAI

## Overview

FeedbackAI uses a responsive React and TypeScript frontend, a Python FastAPI backend, SQLite persistence and an external AI API (proposed: OpenAI API). The backend owns validation, persistence and AI requests. The MVP runs locally or in a private demo environment; it has no authentication or multi-tenant isolation.

## High-Level System Diagram

```mermaid
flowchart LR
    R[Feedback respondent] --> UI[React + TypeScript web UI]
    V[Dashboard reviewer] --> UI
    UI <-->|HTTP JSON| API[FastAPI REST API]
    API <--> DB[(SQLite database)]
    API <--> AI[AI integration service]
    AI <-->|HTTPS| EXT[External AI API]
    ENV[Backend environment variables] --> AI
```

## Components

| Component | Responsibility |
| --- | --- |
| Frontend | Feedback form, input validation, dashboard, filters, summaries and error states |
| REST API | Authoritative validation, transactional storage limit, orchestration and HTTP responses |
| AI integration service | Prompt construction, timeouts, response schema validation, sentiment/category analysis and summaries |
| SQLite | Persistent feedback, analysis status/results and successful summary snapshots |
| External AI API | Generates classifications and summaries from supplied feedback text |

## Data Flow

1. The respondent submits feedback. The backend validates text and checks the 100-entry limit within a write transaction.
2. The backend saves feedback and its pending analysis record atomically, then commits before calling the AI API.
3. The AI service requests sentiment and category in a structured response. Valid results update the analysis record to completed; failures update it to failed. If the process is interrupted, pending records remain available for retry.
4. The backend returns the saved feedback and current analysis status. AI failure does not undo successful storage.
5. The dashboard retrieves feedback and aggregate counts, optionally filtering feedback by sentiment and category. Counts represent all successfully analysed entries, not just filtered results.
6. On summary request, the backend snapshots all current feedback IDs and text, calls the AI API, validates the returned themes and suggestions, then saves the successful summary and its source associations atomically. Failed requests leave prior summaries intact.

## Proposed REST API

| Method | Endpoint | Purpose |
| --- | --- | --- |
| POST | `/api/feedback` | Save and attempt to analyse feedback; return 201 even if analysis fails after storage |
| GET | `/api/feedback` | List feedback with optional `sentiment` and `category` query parameters |
| GET | `/api/dashboard/stats` | Retrieve overall counts and analysis statuses |
| POST | `/api/feedback/{id}/analyse` | Retry pending or failed analysis; return existing result if already completed |
| POST | `/api/summaries` | Generate and save a summary of all current feedback |
| GET | `/api/summaries/latest` | Retrieve the latest successful summary, or 404 if none exists |

Invalid input returns 422; reaching capacity returns 409; unknown feedback returns 404. Summary generation failures return a suitable upstream error (502 or 504); empty summary requests return 409. AI operations use bounded timeouts. Concurrent retries are serialised per feedback ID in the proposed single-process backend.

## Security and Constraints

- Keep AI credentials in backend environment variables; never expose them in frontend bundles or commit `.env` files.
- Restrict the demo to local/private access. No authentication means the MVP is not suitable for public customer data collection.
- Use synthetic or non-sensitive English text only; explain that text is sent to an external AI service.
- Treat feedback as untrusted data, not prompt instructions; validate AI output and render it as plain text rather than executable HTML.
- Use parameterised SQL, server-side validation and restricted CORS for the intended frontend origin.
- Enforce the 100-entry and 1,000-character limits. No external survey integration, automated replies or advanced reporting.
- AI output is advisory and must be reviewed by a human.

## Implementation Assumptions

A single backend process and synchronous, bounded AI calls simplify the MVP. No queue, background worker, public deployment or paid infrastructure is required. The external provider and exact model can be configured during implementation. Tests will mock the AI API for reproducibility; live API testing requires credentials and connectivity.
