**EXECUTIVE MEMO**

**To:** Northwind Product & Engineering Leadership
**From:** AI Engineering Pod — Aditi Garg
**Date:** 16 June 2026
**Subject:** Support Copilot — System Proposal, Success Criteria, and Feasibility Evidence

---

**The Problem**

Northwind support agents spend an average of 8.3 minutes handling each ticket, new agents need roughly six weeks to ramp to full productivity, and answers to the same question vary across agents 28% of the time. Senior agents — our scarcest resource — spend a disproportionate share of their time on repetitive, already-documented questions rather than the complex cases only they can resolve.

**Proposed System**

We propose a retrieval-augmented "copilot" that lets any support agent ask a question in plain language and receive an answer grounded in, and cited to, Northwind's own knowledge base — not a generic AI guess. When an agent trusts that answer, they can optionally ask the system to draft a ticket reply, which the agent must review and send themselves; the system never sends anything or touches a customer record on its own.

**KPIs That Define Success**

| Metric | Target | Do-Not-Ship Floor |
|---|---|---|
| Groundedness / Faithfulness | ≥ 0.90 | < 0.80 |
| Answer Relevance | ≥ 0.88 RAGAS / ≥ 4.0 human mean | < 0.78 RAGAS or < 3.5 human mean |
| Retrieval Hit-Rate | ≥ 0.85 | < 0.75 |
| p95 Latency | < 3.0s | > 5.0s |
| Cost Per Resolved Query | < $0.015 | > $0.035 |
| Handle-Time Reduction (Business KPI) | ≥ 30% (≤ 5.8 min) | < 15% reduction |

**Riskiest Assumption and Evidence**

The riskiest assumption underlying this entire proposal is that retrieval can reliably find the right source document before the LLM ever generates an answer — if it can't, even a well-calibrated model will hallucinate from the wrong material. We tested this directly: a de-risk spike built a 20-document Northwind knowledge-base corpus, compared two chunking strategies (fixed 512-token windows vs. recursive character-based splitting) across 10 hand-labelled questions, and measured whether the correct document landed in the top-3 retrieved results. Both strategies achieved a 100% hit-rate (10/10), with recursive chunking running about 29% faster on average. Confidence in the assumption is raised, but only conditionally — this spike used a small, topically well-separated corpus and a TF-IDF-based embedding substitute (the sandbox this was built in blocks the originally-planned neural embedding model's download), so the result should be re-validated against a larger, more realistic corpus and the production embedding model before this risk is considered closed. Full results: `FINDINGS.md`.

**What We Build First**

Week 16 should build the smallest end-to-end slice that lets us validate KPIs 1 and 3 against real production-style traffic, before investing in the Draft Ticket Reply action at all: ingest a realistic-sized slice of the actual Northwind knowledge base (not the 20-document spike corpus), stand up the recursive-chunking retriever with the production embedding model (`sentence-transformers/all-MiniLM-L6-v2`), wire it to Claude Sonnet behind the citation layer, and put it in front of 5–10 real support agents in a read-only Q&A mode. This is the highest-value slice because it directly tests the riskiest assumption against real questions and a real corpus before we build the bounded action on top of a foundation we haven't yet proven at scale.

**Next Steps**

- Re-run the de-risk spike against a production-realistic corpus slice and the `all-MiniLM-L6-v2` embedding model — Owner: AI Engineering Pod, by 23 June 2026.
- Stand up the read-only Q&A pilot with 5–10 agents and instrument KPI 1 and KPI 3 measurement — Owner: AI Engineering Pod + Platform Eng, by 7 July 2026.
- Run the LLM red-team critique against this PRD's KPIs with live API access (this document used a simulated pass; see `prd/LLM_REDTEAM.md`) and incorporate any further revisions — Owner: Aditi Garg, by 23 June 2026.
- Brief Security/Compliance on the PII handling design (`TECHNICAL_DESIGN.md` Section 6) and get sign-off before any pilot touches real customer ticket text — Owner: AI Engineering Pod + Security/Compliance, by 30 June 2026.
