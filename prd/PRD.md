# Northwind Support Copilot
## Product Requirements Document

**Version:** 1.0 | **Date:** 16 June 2026 | **Author:** Aditi Garg | **Status:** Draft for Review

---

### 1. Problem Statement

Northwind's internal support organization is bottlenecked on knowledge access, not on people. Three groups absorb the cost of this every day:

- **New support agents** take roughly **6 weeks** to ramp to independent ticket handling, most of which is informal shadowing and word-of-mouth product knowledge that isn't centrally written down anywhere a new hire can search.
- **Senior support agents** spend a disproportionate share of their day fielding the same handful of repetitive, well-documented questions (billing, SSO, refund timing) instead of the genuinely hard, ambiguous tickets that need their judgment — internal time-tracking puts agent utilization on repetitive queries at **62%**.
- **Support team managers** deal with an answer-inconsistency problem: a quarterly QA audit found a **28%** inconsistency rate, meaning more than one in four customer-facing answers to the same underlying question varied in a way that wasn't just stylistic — different agents are quoting different numbers, policies, or steps because they're relying on memory or outdated bookmarks rather than a single source of truth.

The current average ticket **handle time is 8.3 minutes**. None of this is a tooling-budget problem — Northwind already has a complete, accurate knowledge base. It's a retrieval problem: the right answer exists, but finding it fast and citing it correctly is left entirely to individual agent memory and search skill.

**Business case.** Assume a support org of 50 agents handling roughly 120 tickets/agent/week (≈ 25,980 tickets/month at 4.33 weeks/month). If average handle time drops from 8.3 to the 5.0-minute target used elsewhere in this PRD, that recovers 3.3 minutes × 25,980 tickets ≈ 1,429 agent-hours per month. At a fully-loaded agent cost of $35/hour, that is roughly **$50,000/month, or ~$600,000/year**, in reclaimed capacity — capacity Northwind can redeploy into harder tickets or use to avoid additional hiring as ticket volume grows, rather than direct cash savings. Separately, if ramp time falls from 6 weeks to the 2-week target, and Northwind hires roughly 40 new agents/year (a typical figure for a support org with this attrition profile), recovering 4 weeks of full productivity per hire at the same loaded rate is worth roughly **$224,000/year** in faster time-to-productivity. Together this is a credible **~$800K/year** opportunity, which is the number this PRD's KPIs are ultimately in service of.

---

### 2. Users and User Stories

**Persona: New Support Agent** (Agent role, 0–6 weeks tenure)

1. As a new support agent, I want to ask a natural-language question and get a cited answer pulled directly from our knowledge base, so that I don't have to interrupt a senior teammate or guess at policy details.
2. As a new support agent, I want the system to show me exactly which document an answer came from, so that I can verify it myself and build trust in the tool instead of blindly copying answers to customers.
3. As a new support agent, I want a draft reply I can review and edit before sending, so that I move faster while staying in control of what actually reaches the customer.

**Persona: Senior Support Agent** (Agent role, established tenure, often informal Team Lead duties)

1. As a senior support agent, I want repetitive, well-documented questions to be pre-answered by the copilot, so that I can spend my time on the genuinely hard, ambiguous tickets that need judgment.
2. As a senior support agent, I want to see the system's confidence level and "requires human review" flag on every draft, so that I know which answers I can approve quickly and which need a closer look.
3. As a senior support agent, I want the system to never autonomously send a reply or change ticket state without my confirmation, so that I'm not held accountable for a mistake the tool made on its own.

**Persona: Support Team Manager** (Admin role)

1. As a support team manager, I want a dashboard of how often the copilot's answers are accepted, edited, or rejected by agents, so that I can tell whether it's actually helping or just adding noise.
2. As a support team manager, I want to be alerted when the copilot's retrieval or faithfulness metrics drop below the do-not-ship floor in production, so that I can pull it out of the workflow before it damages customer trust.
3. As a support team manager, I want handle-time and ramp-time trends broken out by copilot usage, so that I can build a credible business case to leadership for expanding or further investing in the tool.

---

### 3. Scope

#### In Scope — v1

1. **Single-corpus ingestion.** Northwind's internal knowledge base content (markdown/HTML-style documents only — no scanned PDFs or images in v1) is chunked, embedded, and indexed.
2. **Natural-language Q&A with citations.** Agents ask free-text questions and receive retrieval-augmented answers with an explicit source-document citation attached.
3. **Bounded "Draft Ticket Reply" action.** The copilot can compose a suggested customer-facing reply and suggested tags, but cannot send the reply or modify ticket/CRM state without explicit agent approval.
4. **Confidence and review-flag signal.** Every answer surfaces a faithfulness-derived confidence signal and a `requires_human_review` flag.
5. **Usage and quality logging.** Every query, retrieved chunk set, generated answer, and the agent's accept/edit/reject action is logged for the KPI computation described in Section 6.
6. **Agent and Senior Agent/Team Lead consumption views.** The two roles that use this tool day-to-day are supported; Admin-level configuration of the copilot itself is explicitly deferred (see below).

#### Explicitly Out of Scope

1. **Customer-facing chatbot.** v1 is an internal agent-assist tool only; it never talks directly to Northwind's own customers.
2. **Autonomous ticket resolution or auto-send.** Every output requires an explicit human click to send — there is no "auto-pilot" mode in v1.
3. **Multi-language support.** The v1 corpus and prompts are English-only; localization is a future-phase consideration.
4. **Real-time corpus sync from every internal tool.** v1 ingests a curated, periodically-exported corpus; live bidirectional sync from Confluence/Notion/Google Docs is future work (the longer-term direction is sketched in the Technical Design doc's deployment section).
5. **Model fine-tuning.** v1 relies on prompting and retrieval against an off-the-shelf LLM; no custom model training is in scope.

---

### 4. Functional Requirements

1. The system shall accept a free-text question from an agent and return an answer grounded in the ingested corpus within the latency target defined in Section 5.
2. The system shall attach at least one explicit citation (source document name) to every answer; answers with no retrievable supporting context shall be flagged "low confidence" rather than answered with unwarranted certainty.
3. The system shall compute and expose a faithfulness/groundedness score for each answer, gated against the do-not-ship floor defined in Section 6.
4. The system shall offer a "Draft Ticket Reply" action that produces a suggested customer-facing reply and suggested ticket tags, for agent review only.
5. The system shall never transmit a reply to a customer or modify ticket state (status, tags, assignment) without an explicit agent confirmation click.
6. The system shall log every query, its retrieved chunks, the generated answer, and the agent's accept/edit/reject action for later quality auditing and KPI computation.
7. The system shall detect questions that fall outside the ingested corpus's topic scope and return an explicit "I don't have information on this" response rather than guessing.
8. The system shall redact or exclude detected PII (customer email addresses, names, account numbers) from any content written to the vector store or sent to the LLM, per the pre-processing rules defined in the Technical Design document.

---

### 5. Non-Functional Requirements

- **p95 latency:** < 3 seconds end-to-end (query submission to answer display).
- **Cost ceiling:** < $0.02 per resolved query.
- **Availability:** 99.5% uptime for the copilot service.
- **Data privacy:** no PII stored in the vector store; queries are not logged to any third party.
- **Scalability:** the system must support 50 concurrent agents without latency degradation beyond the target above.

---

### 6. Success Metrics / KPIs

**KPI 1 — Groundedness / Faithfulness**

| Field | Value |
|---|---|
| Definition | % of system answers where every claim is fully supported by the retrieved context chunks, with no information hallucinated beyond the retrieved text |
| Measurement Method | RAGAS faithfulness score using GPT-4 as judge over 100 manually curated (question, context, answer) triples |
| Target | ≥ 0.90 |
| Do-Not-Ship Floor | < 0.80 |

**KPI 2 — Answer Relevance**

| Field | Value |
|---|---|
| Definition | % of answers that directly and fully address the user's question (not off-topic, not partial) |
| Measurement Method | RAGAS `answer_relevancy` score; also a human spot-check of 50 answers rated on a 1–5 scale |
| Target | ≥ 0.88 RAGAS score; ≥ 4.0 human mean |
| Do-Not-Ship Floor | < 0.78 RAGAS or < 3.5 human mean |

**KPI 3 — Retrieval Hit-Rate**

| Field | Value |
|---|---|
| Definition | % of queries where the document containing the ground-truth answer appears in the top-3 retrieved chunks |
| Measurement Method | Run 100 labelled (question → source document) pairs against the live retriever; count hits |
| Target | ≥ 0.85 |
| Do-Not-Ship Floor | < 0.75 |

**KPI 4 — p95 Latency**

| Field | Value |
|---|---|
| Definition | 95th-percentile end-to-end response time from query submission to answer display, measured over 500 production-equivalent requests |
| Measurement Method | Locust load test against the staging endpoint; record p95 from the Locust report |
| Target | < 3.0 seconds |
| Do-Not-Ship Floor | > 5.0 seconds |

**KPI 5 — Cost Per Resolved Query**

| Field | Value |
|---|---|
| Definition | Total API cost (embedding + LLM completion) plus infrastructure cost, divided by the number of queries that received a grounded answer (faithfulness ≥ 0.85) |
| Measurement Method | LLM provider token dashboard + infrastructure cost (AWS CloudWatch) ÷ resolved-query count over a 7-day window |
| Target | < $0.015 per resolved query |
| Do-Not-Ship Floor | > $0.035 per resolved query |

**KPI 6 — Handle-Time Reduction** (Business KPI)

| Field | Value |
|---|---|
| Definition | % reduction in average support ticket handle time when agents use the copilot vs. baseline (8.3 min) |
| Measurement Method | A/B test — 20 agents with the copilot vs. 20 without, for 2 weeks; compare mean handle time from CRM timestamp data |
| Target | ≥ 30% reduction (handle time ≤ 5.8 min) |
| Do-Not-Ship Floor | < 15% reduction |

---

### 7. Risks and Assumptions

| # | Risk | One-line summary |
|---|---|---|
| 1 | 🎯 Retrieval miss rate too high | Riskiest assumption — wrong chunks retrieved cause hallucination at the source, regardless of LLM quality. |
| 2 | Faithfulness failure | LLM adds plausible but ungrounded detail even when the correct chunks are retrieved. |
| 3 | p95 latency exceeds 3s | Under concurrent load of 50 agents, end-to-end latency could breach the target. |
| 4 | Corpus drift | Support documents go stale, and the system returns outdated policy information with unwarranted confidence. |
| 5 | PII leakage | Customer email or account numbers appear in embedded chunks and are echoed back in LLM responses. |

Full likelihood/impact scoring, mitigation strategies, owners, and status for each of these five risks are in `design/RISK_REGISTER.md`. Risk #1 is explicitly tested in the de-risk spike (`spike/spike.py`); see `FINDINGS.md` for results.
