# Data Model — FeedbackAI

## Overview

The MVP uses SQLite with three principal entities (Feedback, FeedbackAnalysis and Summary) and one association entity (SummaryFeedback). No User table is required because authentication is outside the MVP scope.

## Entity Relationship Diagram

```mermaid
erDiagram
    FEEDBACK ||--|| FEEDBACK_ANALYSIS : has
    FEEDBACK ||--o{ SUMMARY_FEEDBACK : included_in
    SUMMARY ||--|{ SUMMARY_FEEDBACK : contains
    FEEDBACK {
        integer id PK
        text content
        text created_at
    }
    FEEDBACK_ANALYSIS {
        integer feedback_id PK, FK
        text status
        text sentiment
        text category
        text updated_at
        text analysed_at
    }
    SUMMARY {
        integer id PK
        text themes_json
        text suggestions_json
        integer source_count
        text created_at
    }
    SUMMARY_FEEDBACK {
        integer summary_id PK, FK
        integer feedback_id PK, FK
    }
```

## Entity 1 — Feedback

| Field | SQLite type | Constraints / meaning |
| --- | --- | --- |
| id | INTEGER | Primary key |
| content | TEXT | Required, non-blank, maximum 1,000 characters |
| created_at | TEXT | Required UTC ISO 8601 timestamp |

Stores original feedback. The MVP does not support editing or deleting feedback through the API.

## Entity 2 — FeedbackAnalysis

| Field | SQLite type | Constraints / meaning |
| --- | --- | --- |
| feedback_id | INTEGER | Primary key and foreign key to Feedback.id |
| status | TEXT | Required: pending, completed or failed |
| sentiment | TEXT | Nullable: positive, neutral or negative |
| category | TEXT | Nullable: bug report, feature request, complaint, compliment or general feedback |
| updated_at | TEXT | Required UTC ISO 8601 timestamp |
| analysed_at | TEXT | Nullable UTC timestamp of successful analysis |

Each feedback record has one analysis record, created in the same transaction. Pending and failed analyses have null labels and analysed_at. Completed analyses require valid labels and analysed_at. Retrying updates the existing analysis record rather than duplicating it.

## Entity 3 — Summary

| Field | SQLite type | Constraints / meaning |
| --- | --- | --- |
| id | INTEGER | Primary key |
| themes_json | TEXT | Required JSON array of non-empty theme strings |
| suggestions_json | TEXT | Required JSON array of non-empty suggestion strings |
| source_count | INTEGER | Required, between 1 and 100 |
| created_at | TEXT | Required UTC ISO 8601 timestamp |

Stores successful AI-generated summary snapshots. The latest summary is selected by created_at descending, then id descending. Failed generations are not stored as successful summaries.

## Entity 4 — SummaryFeedback

| Field | SQLite type | Constraints / meaning |
| --- | --- | --- |
| summary_id | INTEGER | Foreign key to Summary.id; part of composite primary key |
| feedback_id | INTEGER | Foreign key to Feedback.id; part of composite primary key |

Tracks the exact feedback records included in each summary. A feedback entry may appear in multiple summaries. Each summary must reference at least one feedback entry. The source_count must equal the number of associated rows.

## Integrity and Implementation Rules

- Enable SQLite foreign keys on every connection using `PRAGMA foreign_keys = ON`.
- Use primary keys, NOT NULL constraints and CHECK constraints for length, enumerated labels, status consistency and source-count range. Validate whitespace and JSON array contents in the backend.
- Check the maximum of 100 feedback records and insert feedback plus its pending analysis in one write transaction (`BEGIN IMMEDIATE`) to prevent concurrent submissions exceeding the limit.
- Insert a summary and its association rows in one transaction; enforce non-empty sources and matching source_count in the application service.
- Store UTC timestamps consistently. Keep feedback immutable so summary sources remain traceable.
- Add indexes on analysis sentiment and category, feedback created_at, summary created_at, and SummaryFeedback.feedback_id for filtering and lookups.
- Derive dashboard totals and sentiment counts using database queries rather than storing redundant counters. Exclude pending and failed analysis from sentiment counts, but report their statuses separately.
- Do not store API keys, personal profiles or raw provider error payloads in the database.

## Example Records (Synthetic)

| Feedback ID | Content | Status | Sentiment | Category |
| --- | --- | --- | --- | --- |
| 1 | The dashboard is easy to use. | completed | positive | compliment |
| 2 | Please add an export option. | completed | neutral | feature request |
| 3 | The form crashes when I submit. | completed | negative | bug report |
| 4 | I would like more options. | pending | NULL | NULL |

A summary generated from these four entries would have source_count = 4 and four SummaryFeedback rows, including the pending entry because summaries use original feedback text, not only completed classifications.
