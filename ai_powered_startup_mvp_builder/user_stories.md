# User Stories — FeedbackAI

These stories implement the scope defined in `mvp_concept.md`. A respondent submits feedback; a reviewer (founder, business owner, product manager or UX researcher) uses the private demo dashboard. Roles describe usage, not authenticated accounts.

## User Story 1 — Submit feedback
As a respondent, I want to submit written feedback so that I can share my experience quickly.

**Acceptance criteria:** A non-blank submission of up to 1,000 characters is saved with a unique ID and timestamp; a success message is displayed only after saving. AI analysis is attempted after saving.

## User Story 2 — Validate feedback
As a respondent, I want clear validation messages so that I can correct invalid input before submission.

**Acceptance criteria:** Blank or whitespace-only input and text exceeding 1,000 characters are rejected by both the UI and API; invalid submissions create no database record. The form explains that only English, non-sensitive text is supported.

## User Story 3 — Respect storage limits
As a business owner, I want the demo to enforce its storage limit so that the MVP remains manageable.

**Acceptance criteria:** Up to 100 feedback entries can be stored; a subsequent submission is rejected with a clear message. The server enforces the limit transactionally even for concurrent requests.

## User Story 4 — Analyse sentiment
As a product manager, I want AI to classify feedback sentiment so that I can identify customer satisfaction trends.

**Acceptance criteria:** Successful analysis stores exactly one of positive, neutral or negative; invalid AI output is rejected; pending or failed analysis is labelled rather than treated as neutral.

## User Story 5 — Categorise feedback
As a founder, I want AI to categorise feedback so that I can identify common types of requests.

**Acceptance criteria:** Successful analysis assigns one category from bug report, feature request, complaint, compliment or general feedback. Sentiment and category are saved together only after validation.

## User Story 6 — View dashboard
As a reviewer, I want to see stored feedback and sentiment counts so that I can understand the overall response.

**Acceptance criteria:** The dashboard displays feedback text, submission time, analysis status and available labels; counts are derived from successfully analysed entries; an empty database displays an empty state.

## User Story 7 — Filter feedback
As a UX researcher, I want to filter feedback by category and sentiment so that I can focus on relevant responses.

**Acceptance criteria:** Either filter can be applied independently or together; combined filters use AND logic; clearing filters restores all entries; no matches display an empty state. Unanalysed records are shown when no label filter is selected.

## User Story 8 — Generate AI summaries
As a founder, I want an AI-generated summary of feedback so that I can identify recurring themes and possible improvements.

**Acceptance criteria:** A reviewer can request a summary of all stored feedback; the result includes themes and suggested improvements and is saved with its source count and timestamp. An empty dataset cannot generate a summary. Output is labelled AI-generated and requires human review.

## User Story 9 — Handle AI failures
As a reviewer, I want feedback to remain available when the AI service fails so that customer submissions are not lost.

**Acceptance criteria:** An AI timeout, quota error or invalid response leaves the feedback saved and marks analysis failed; a reviewer can retry failed or pending analysis; failed summary generation displays an error without saving a fabricated summary or overwriting a previous successful one.

## User Story 10 — Use on different devices
As a respondent or reviewer, I want the application to work on desktop and mobile browsers so that I can use it conveniently.

**Acceptance criteria:** The form and dashboard are usable at 375 px and 1280 px viewport widths without page-level horizontal scrolling; fields have accessible labels, controls are keyboard-operable and error messages are readable.
