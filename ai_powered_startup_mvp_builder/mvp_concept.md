# MVP Concept - FeedbackAI

## Problem Statement

Startups and small businesses often collect customer feedback through emails, surveys, and online forms. Reviewing this feedback manually can be time-consuming, inconsistent, and difficult to manage as the number of responses increases.

FeedbackAI is an AI-powered web application that centralises customer feedback and uses artificial intelligence to analyse sentiment, categorise responses, and generate concise summaries. The MVP aims to help teams identify recurring customer concerns and prioritise product improvements without manually reviewing every response.

## Target Users

- Startup founders who need to understand customer needs.
- Small business owners who want to improve customer satisfaction.
- Product managers who need to prioritise feature requests and improvements.
- UX researchers who need to identify recurring themes in user feedback.

## Core Features

1. **Feedback Submission:** Provide a form for users to submit written feedback with input validation.
2. **AI Sentiment Analysis:** Classify feedback as positive, neutral, or negative.
3. **AI Feedback Categorisation:** Automatically assign feedback to categories such as bug reports, feature requests, complaints, compliments, or general feedback.
4. **Feedback Dashboard:** Display stored feedback, sentiment counts, and category filters in a central interface.
5. **AI-Generated Summaries:** Summarise recurring themes and suggest potential areas for improvement based on collected feedback.

## Constraints

- The MVP will be a responsive web application for desktop and mobile browsers.
- No user authentication, account management, or multi-tenant support in the initial release; the dashboard is intended for a local or private demonstration.
- The application will support a maximum of 100 feedback entries and 1,000 characters per entry.
- Only English-language, text-based feedback will be supported.
- Feedback will be stored in a lightweight local SQLite database.
- AI analysis will depend on an external AI API, internet connectivity, and available API quota.
- AI API credentials must be stored securely on the backend using environment variables.
- Only synthetic or non-sensitive feedback should be used for demonstration purposes.
- AI-generated classifications and summaries may be inaccurate and should be reviewed by a human before informing decisions.
- Third-party survey integrations, automated replies, and advanced reporting are outside the MVP scope.
