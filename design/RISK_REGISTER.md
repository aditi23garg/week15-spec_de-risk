# Northwind Support Copilot — Risk Register

**Version:** 1.0 | **Date:** 16 June 2026 | **Author:** Aditi Garg

| # | Risk | Category | Likelihood (1–5) | Impact (1–5) | Risk Score | Mitigation Strategy | Owner | Status |
|---|---|---|---|---|---|---|---|---|
| 1 | 🎯 Retrieval miss rate too high, causing the LLM to generate answers from irrelevant chunks (hallucination at source) | Technical — Retrieval | 4 | 5 | 20 | Run a de-risk spike comparing two chunking strategies' hit-rate before building the full pipeline; add a CrossEncoder reranker as a fallback if hit-rate is below target; surface a "low confidence" badge to agents when retrieval similarity is weak | Aditi Garg (AI Eng) | Tested — see `FINDINGS.md` |
| 2 | Faithfulness failure — LLM adds plausible but ungrounded information even when the correct chunks are retrieved | Technical — Generation | 3 | 5 | 15 | Constrain the system prompt to explicitly instruct "answer only from the provided context"; run RAGAS faithfulness scoring continuously in production as KPI 1's guardrail; auto-disable the Draft Ticket Reply action if live faithfulness drops below the 0.80 floor | AI Eng Pod | Open — mitigated by design, not yet measured live |
| 3 | p95 latency exceeds 3s under concurrent load of 50 agents | Technical — Performance | 3 | 3 | 9 | Load-test with Locust before launch; cache embeddings for repeated/common questions; horizontally scale the orchestration service; set the 5.0s do-not-ship floor as a hard launch gate | Platform/Infra Eng | Open — planned for Week 16 load test |
| 4 | Corpus drift — support documents go stale, causing the system to return outdated policy information confidently | Process | 4 | 3 | 12 | Tag every document with `last_updated`; nightly re-index job re-embeds changed docs; flag answers sourced from documents older than 120 days with an "may be outdated" notice | Content/Knowledge Owner | Open — process not yet automated |
| 5 | PII leakage — customer email or account numbers appear in embedded chunks and are returned in LLM responses | Compliance/Privacy | 2 | 5 | 10 | Regex + NER-based PII scrub at ingestion time (before embedding) and at output time (before display); see `TECHNICAL_DESIGN.md` Section 6 for the full two-stage design | Security/Compliance + AI Eng | Open — design complete, not yet implemented |

> 🎯 **Riskiest Assumption (Risk #1):** Retrieval quality is the single greatest risk to system trustworthiness. If the retriever returns wrong chunks, even a perfectly calibrated LLM will hallucinate. This assumption is directly tested in the De-risk Spike. See FINDINGS.md.

---

**Scoring key:** Risk Score = Likelihood × Impact (max 25). Scores ≥ 15 are launch-blocking until mitigated or explicitly accepted by Product + Engineering leadership.
