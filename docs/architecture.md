# Architecture: Weekly Product Review Pulse

## 1. System Overview
The system automates the ingestion, analysis, and reporting of Google Play Store reviews for the Groww platform. It uses a modular pipeline to fetch reviews, cluster feedback using embeddings, summarize insights using the Groq LLM API, and deliver the final weekly report via a custom-built MCP (Model Context Protocol) server.

## 2. Core Components

### 2.1. Data Ingestion Module
- **Source:** Google Play Store.
- **Scope:** Groww app reviews only (configurable window, e.g., last 8–12 weeks).
- **Function:** Fetches raw review data, filters out noise, and performs necessary data sanitization (like PII scrubbing) before sending it to the reasoning engine.

### 2.2. Reasoning & Analysis Engine
- **Clustering:** Uses text embeddings and density-based clustering algorithms (e.g., UMAP + HDBSCAN) to group similar feedback and identify recurring themes.
- **LLM Summarization:** Processes clustered data using Groq to name top themes, extract representative verbatim quotes, and propose actionable ideas.
- **Validation:** Enforces strict validation to ensure that any quote extracted by Groq appears exactly as it does in the real review text, preventing hallucinations.

### 2.3. Output Generation Module
- **Report Rendering:** Formats the analyzed data into a concise, structured narrative containing:
  - Top themes & frequency.
  - Verbatim user quotes.
  - Actionable ideas for the product/engineering teams.
  - A short "Who this helps" section.
- **Payload Structuring:** Prepares the final text and HTML structures required for documentation and email.

### 2.4. Delivery & Integration (Remote Delivery Server)
- **Role:** A dedicated remote API server hosted on Railway (`https://web-production-932ee.up.railway.app`) handles all external system interactions.
- **Functionality:** 
  - Exposes `POST /append_to_doc` to append the weekly report as a plain text section to a single running document (the system of record).
  - Exposes `POST /create_email_draft` to create a Gmail draft for stakeholder notification that includes a summary of the report.
- **Security:** The core agent acts purely as an HTTP client connecting to the remote server. It does not embed credentials or call external REST APIs directly, delegating all human-visible delivery to the remote server which handles internal approvals.

## 3. Workflow & Data Flow
1. **Trigger:** Scheduled weekly cron job (e.g., Monday morning IST) or manual CLI trigger for a specific ISO week backfill.
2. **Ingest:** Fetch Play Store reviews for Groww for the target timeframe.
3. **Scrub:** Remove PII and sanitize the review text.
4. **Analyze:** Generate embeddings, cluster, and synthesize themes via LLM.
5. **Generate:** Create the structured report payload.
6. **Deliver:** The agent invokes tools on the custom MCP server to append to the Doc and send the notification email.

## 4. Key Architectural Requirements
- **Idempotency:** Re-running the pipeline for the same product and ISO week must not create duplicate Doc sections or duplicate email sends. This is enforced with a stable section anchor in the document and a run-scoped idempotency check for notifications.
- **Auditability:** Every run must log delivery identifiers (e.g., document heading IDs, message IDs) and sufficient metadata to answer “what was sent when, for which week?”.
- **Safety & Quality:** PII scrubbing must happen before LLM processing. Reviews must be treated as untrusted data (not instructions) to prevent prompt injection. Hard cost and token limits must be enforced per run.

## 5. Explicit Non-Goals
- Support for platforms other than Google Play Store (e.g., iOS App Store is explicitly out of scope).
- Support for products other than Groww.
- Automated replies to reviews on the Play Store.
- Real-time or daily review monitoring.
