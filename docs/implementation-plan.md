# Implementation Plan: Weekly Product Review Pulse

This document outlines the phase-wise implementation strategy for building the Weekly Product Review Pulse system for the Groww platform on the Google Play Store, adhering to the specifications in `problemstatement.md` and `architecture.md`.

---

## Phase 1: Foundation & Data Ingestion
**Goal:** Successfully fetch, sanitize, and store raw Google Play Store reviews for the Groww app.

* **Task 1.1: Project Setup**
  * Initialize the project repository and Python environment.
  * Define configuration management for environment variables (e.g., Groq API keys).
* **Task 1.2: Play Store Scraper**
  * Implement the scraper/API integration to fetch reviews specifically for the Groww app.
  * Add filtering logic to pull reviews within a configurable window (e.g., last 8 weeks) and language (English).
* **Task 1.3: Data Sanitization & Safety**
  * Implement a robust PII scrubbing module to sanitize raw review text before it reaches any LLM or downstream service.
  * Save all intermediate data strictly in `.json` format to ensure seamless integration between phases.
* **Task 1.4: Data Normalization**
  * Filter out unhelpful reviews (e.g., less than 8 words, containing emojis, or non-English).
  * Strip out unnecessary metadata keys to keep the data payload lean before passing it to the ML engine.

## Phase 2: Reasoning & Analysis Engine
**Goal:** Process the normalized reviews to extract meaningful themes, quotes, and actionable insights.

* **Task 2.1: Embeddings & Clustering**
  * Generate text embeddings (using `sentence-transformers`) for the explicitly *normalized* reviews.
  * Implement density-based clustering (using UMAP + native `scikit-learn` HDBSCAN for better Windows compatibility) to group semantically similar reviews into clusters.
* **Task 2.2: LLM Summarization Pipeline**
  * Develop Groq LLM prompts to analyze each cluster using the `llama-3.3-70b-versatile` model.
  * **Rate Limit Enforcement:** Design the pipeline to strictly respect Groq's constraints (30 Requests/min, 1K Requests/day, 12K Tokens/min, 100K Tokens/day).
  * Extract top themes, select representative verbatim quotes, and generate actionable ideas for the product/engineering teams.
* **Task 2.3: Quote Validation System**
  * Implement strict validation checks to ensure any quote returned by Groq is an exact substring of the original review text, eliminating hallucinations.

## Phase 3: Remote Delivery Server Integration
**Goal:** Integrate with the custom REST API server hosted externally that handles delivery (Docs and Email).

* **Task 3.1: Server Registration (Completed)**
  * The server is already developed and hosted externally on Railway (`https://web-production-932ee.up.railway.app`).
* **Task 3.2: Google Docs API Endpoint Documentation**
  * Target Endpoint: `POST /append_to_doc`
  * Functionality: Appends plain text content (a new dated section) to the target Google Doc (the system of record).
* **Task 3.3: Email Notification API Endpoint Documentation**
  * Target Endpoint: `POST /create_email_draft`
  * Functionality: Creates a stakeholder email draft (via Gmail) containing a summary.

## Phase 4: Output Generation & Pipeline Orchestration
**Goal:** Connect the ingestion, analysis, and MCP delivery modules into a cohesive, robust pipeline.

* **Task 4.1: Report Rendering**
  * Create templates to format the LLM outputs (themes, quotes, actions) into plain text for Google Docs (since formatting is not supported) and HTML for Email payloads.
* **Task 4.2: Idempotency & Auditability**
  * Implement run-scoped idempotency checks to guarantee that running the pipeline multiple times for the same ISO week doesn't result in duplicate Doc sections or emails.
  * Add audit logging to record delivery identifiers (Doc heading IDs, Message IDs) and run metadata.
* **Task 4.3: End-to-End Orchestration & API Integration**
  * Implement an HTTP client to send POST requests to the remote server hosted at `https://web-production-932ee.up.railway.app`.
  * Create the main entry point that sequences: Ingest -> Scrub -> Analyze -> Render -> Call Remote Delivery Server endpoints.

## Phase 5: Scheduling & Pipeline Deployment
**Goal:** Automate the pipeline and finalize the system for production use (note: the MCP server is already hosted externally, so only the client pipeline needs deployment).

* **Task 5.1: Scheduling**
  * Set up the cron job or scheduled task trigger (e.g., every Monday morning IST).
  * Implement a CLI interface to allow manual runs/backfills for specific ISO weeks.
* **Task 5.2: Final Testing & Optimization**
  * Conduct end-to-end dry runs.
  * Monitor token usage and optimize cost/limits per run.
  * Finalize documentation.
