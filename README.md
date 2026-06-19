# 🤖 Northwind Support Copilot

### Spec & De-risk — Week 15 Mini-Project

**Futurense × IIT Gandhinagar | PG Diploma in AI-ML | Cohort 1**

> A spec-and-de-risk package for a retrieval-augmented support copilot: a full PRD with measurable KPIs, a technical design with typed data contracts, two rendered architecture diagrams, and a real, runnable retrieval spike that tests the riskiest assumption before a single line of the production system gets built.

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)
![ChromaDB](https://img.shields.io/badge/Vector%20Store-ChromaDB-1aa6b7)
![Embeddings](https://img.shields.io/badge/Embeddings-Sentence%20Transformers%20(design)-orange)
![Pydantic](https://img.shields.io/badge/Data%20Contracts-Pydantic%20v2-e92063)
![Tier](https://img.shields.io/badge/Tier-A%20(Advanced)-success)

---

## 🗂️ What Is This Project?

Northwind support agents currently spend an average of 8.3 minutes per ticket, take roughly six weeks to fully ramp, and give inconsistent answers to the same question 28% of the time. This project specs out — and partially de-risks — a proposed fix: a retrieval-augmented "copilot" that answers agent questions from Northwind's own knowledge base, cites its sources, and optionally drafts (never sends) a ticket reply for a human to review. The work here is a **spec-and-de-risk package**, not the production build itself: it defines what success looks like in measurable terms, designs the system end-to-end with typed data contracts, identifies the single riskiest assumption the whole proposal depends on, and then actually tests that assumption with a runnable experiment rather than just asserting it will work.

The package is organized so a reader can move from "why does this matter" (the PRD and executive memo) to "how would it actually be built" (the technical design and diagrams) to "what evidence do we have that it will work" (the de-risk spike and its findings) without having to take anything on faith. Every claim about retrieval quality in this repository is backed by a script that actually ran, against a real (if intentionally small) corpus, with results saved to `spike/results.json` rather than described in the abstract.

## 📁 Repository Structure

```
Week 15 Mini Project/
├── prd/
│   ├── PRD.md                          — Product requirements: problem, users, scope, KPIs, risks
│   └── LLM_REDTEAM.md                  — Adversarial LLM critique of the PRD's own KPIs
├── design/
│   ├── TECHNICAL_DESIGN.md             — Architecture, data contracts, cost model, failure modes
│   └── RISK_REGISTER.md                — 5 scored risks; Risk #1 flagged as riskiest assumption
├── diagrams/
│   ├── architecture_diagram.mmd        — Mermaid source: full pipeline flowchart
│   ├── sequence_diagram.mmd            — Mermaid source: request/response sequence
│   ├── architecture_diagram.png        — Rendered PNG (matplotlib+networkx; see Bonus notes)
│   ├── sequence_diagram.png            — Rendered PNG (matplotlib; see Bonus notes)
│   ├── render_diagrams.py              — Script that generates both PNGs from scratch
│   └── BONUS_CLOUDAIRY_NOTES.md        — Bonus: Cloudairy adaptation critique
├── spike/
│   ├── corpus/                         — 20 realistic Northwind knowledge-base documents
│   ├── spike.py                        — Runnable de-risk spike (chunking strategy comparison)
│   ├── requirements.txt                — Spike-only Python dependencies
│   ├── results.json                    — Actual spike output (committed, not regenerated)
│   └── chroma_db/                      — Local vector store (auto-created at runtime, gitignored)
├── FINDINGS.md                         — What the spike actually showed, using real numbers only
├── EXEC_MEMO.md                        — One-page, interview-ready executive summary
├── README.md                           — You are here
└── .gitignore
```

## 🚀 Quick Start

### Prerequisites

- Python 3.10 or later
- `pip`
- No API keys required to run the spike — it uses a fully local, offline embedding method (see "Important Adaptation" below)

### Installation

```bash
cd "Week 15 Mini Project"
pip install -r spike/requirements.txt
pip install matplotlib networkx   # only needed if you want to re-render the diagram PNGs
```

### Running the De-risk Spike

```bash
cd spike
python spike.py
```

This loads all 20 corpus documents, builds two chunking strategies, embeds and indexes both into local ChromaDB collections, runs all 10 test questions against each, prints three Rich-formatted tables to the terminal, and overwrites `results.json` with the fresh run. It should complete in well under a minute and will not make any network calls.

### Rendering the Diagrams

```bash
cd diagrams
python render_diagrams.py
```

This regenerates `architecture_diagram.png` and `sequence_diagram.png` from scratch using only matplotlib and networkx — no Graphviz, no Node.js, no internet access. The Mermaid source files (`.mmd`) can also be pasted into [mermaid.live](https://mermaid.live) for an interactive rendering.

## 📋 Deliverables Guide

**PRD (`prd/PRD.md`)** is the product requirements document: the problem statement with real cost figures, three user personas each with three user stories, in/out of scope decisions, functional and non-functional requirements, and — most importantly — six KPIs, each with a definition, measurement method, target, and do-not-ship floor. Look here first to understand *why* this system is worth building and *how success will be judged*.

**Technical Design (`design/TECHNICAL_DESIGN.md`)** is the engineering blueprint: a full architecture narrative, eight importable Pydantic v2 data contracts that define every object passing between pipeline stages, the specific component choices (embedding model, LLM, vector store, chunking parameters) with justification, a full specification of the one bounded action this system is allowed to take, a metric tree connecting all six KPIs to the one business outcome, and a Tier A non-functional plan covering cost modeling, PII handling, failure modes, and deployment. Look here to understand *how the system would actually be built*.

**Risk Register (`design/RISK_REGISTER.md`)** scores five concrete risks by likelihood × impact and flags the single riskiest assumption — that retrieval quality is high enough to trust — which is the exact thing the de-risk spike tests. Look here to understand *what could go wrong and what's being done about it*.

**Architecture Diagram (`diagrams/architecture_diagram.mmd` / `.png`)** shows the full pipeline left to right: document ingestion through chunking, embedding, the vector store, retrieval, prompt assembly, the LLM call, the citation/faithfulness layer, and the optional bounded action. Look here for the system's overall shape in one glance.

**Sequence Diagram (`diagrams/sequence_diagram.mmd` / `.png`)** shows the same system as a timeline of actual messages between components for a single agent question, including the optional "Draft Ticket Reply" branch shown as a clearly separated, dashed, human-gated path. Look here to understand the actual call-and-response pattern, not just the static architecture.

**De-risk Spike (`spike/spike.py`)** is a complete, runnable experiment comparing two chunking strategies' retrieval hit-rate against 10 hand-labelled questions, using ChromaDB and a fully offline embedding method. Look here (and run it yourself) to see the actual code behind every number in `FINDINGS.md`.

**FINDINGS.md** reports what the spike's real, unmodified output showed — both strategies' full per-question results, the comparison, and an honest assessment of how much confidence this should and shouldn't buy. Look here for the evidence behind every retrieval-related claim elsewhere in this repository.

**LLM Red-team (`prd/LLM_REDTEAM.md`)** is an adversarial review of this PRD's own six KPIs, written from a "skeptical staff engineer" persona, identifying which KPIs are vague, gameable, or unrealistic, followed by a revised KPI table with annotated changes. Look here to see the PRD's success metrics get stress-tested rather than taken at face value.

**EXEC_MEMO.md** condenses the entire project to one page: the problem, the proposed system, the KPI table, the riskiest assumption and its evidence, what to build first, and four concrete next steps with owners and dates. Look here if you only have two minutes.

## 📊 Key Findings at a Glance

| Strategy | # Chunks | Hit Rate (10 Qs) | Avg Latency (ms) |
|---|---|---|---|
| Fixed (512 tok / 50 overlap) | 29 | 100% | 2.184 |
| Recursive (1500 char / 150 overlap) | 46 | 100% | 1.559 |

Both chunking strategies retrieved the correct source document for all 10 test questions, so the spike's recommendation comes down to the latency tie-breaker: recursive character-based chunking, which ran about 29% faster on average. For Week 16, this means the team can move forward with reasonable (though not yet fully validated — see `FINDINGS.md`'s confidence caveats around corpus size and the TF-IDF embedding substitute) confidence that retrieval itself is not the system's weak point, and should prioritize re-running this same evaluation against a larger, more realistic corpus and the production embedding model before treating Risk #1 as closed.

## 🎯 KPIs at a Glance

| KPI | Target | Do-Not-Ship Floor |
|---|---|---|
| 1. Groundedness / Faithfulness | ≥ 0.90 | < 0.80 |
| 2. Answer Relevance | ≥ 0.88 RAGAS / ≥ 4.0 human | < 0.78 RAGAS or < 3.5 human |
| 3. Retrieval Hit-Rate | ≥ 0.85 | < 0.75 |
| 4. p95 Latency | < 3.0s | > 5.0s |
| 5. Cost Per Resolved Query | < $0.015 | > $0.035 |
| 6. Handle-Time Reduction (Business KPI) | ≥ 30% (≤ 5.8 min) | < 15% reduction |

## 💭 Reflection

**Which KPI was hardest to make measurable and why?** Cost Per Resolved Query (KPI 5) was the hardest to pin down precisely, because "resolved" is a quality judgment, not a simple count — defining the denominator as "queries that received a grounded answer" initially seemed like the right way to make the metric reflect value delivered rather than raw volume, but the LLM red-team in `prd/LLM_REDTEAM.md` correctly identified that this creates a perverse incentive: the system can improve its own headline cost number by answering fewer questions more conservatively. Getting this metric right required separating "is it cheap" from "is it good" into two numbers that can't be traded off against each other inside a single ratio, which took a full revision pass to fix properly.

**What is your riskiest assumption, and did the spike raise or lower your confidence in it?** The riskiest assumption is that the retriever can reliably surface the correct source document before the LLM ever sees a question — if it can't, no amount of prompt engineering downstream fixes a hallucination caused by the wrong context. The spike modestly raised confidence: both chunking strategies hit 100% retrieval accuracy across all 10 test questions, ruling out the worst-case scenario that retrieval is fundamentally too noisy to work on this kind of content at all. But it didn't raise confidence as much as the headline number suggests, because the corpus was small and topically clean, the test questions shared vocabulary with their source documents, and the embedding method used was a TF-IDF substitute rather than the production neural embedding model — all three of which make this an easier retrieval problem than what Northwind's real knowledge base and real agent questions will present.

**If you had to cut scope to ship in half the time, what would you cut first and why?** The Draft Ticket Reply bounded action would be the first thing cut. The core Q&A-with-citations loop is the part of the system that does the actual work of reducing handle time and is also the part the de-risk spike validated; the draft-reply feature is a second LLM call layered on top that adds real engineering surface area (a second prompt, additional guardrails, the human-in-the-loop UI) for a feature that only matters once the underlying retrieval and faithfulness numbers are already trustworthy. Shipping Q&A alone first also lets the team collect real KPI 1 and KPI 3 production data before committing further engineering effort to a feature built on top of an unproven foundation — which is exactly the sequencing recommended in `EXEC_MEMO.md`'s "What We Build First" section.

## 🏆 Tier Achieved: **Tier A (Advanced)**

- ✅ PRD with 6 measurable KPIs (target + do-not-ship floor each)
- ✅ Technical design doc with 8 Pydantic v2 data contracts
- ✅ Architecture diagram (Mermaid source + rendered PNG)
- ✅ Sequence diagram (Mermaid source + rendered PNG)
- ✅ Risk register: 5 risks scored, riskiest assumption flagged and tested
- ✅ 20-document realistic Northwind corpus
- ✅ De-risk spike: fixed vs. recursive chunking comparison, actually run
- ✅ Spike uses a fully offline, free embedding method (no API key required)
- ✅ LLM red-team of PRD KPIs with full critique and revised KPI table
- ✅ FINDINGS.md with actual (non-fabricated) retrieval hit-rate results
- ✅ EXEC_MEMO.md: interview-ready, one-page artifact
- ✅ Tier A: cost model, PII/privacy plan, failure-mode table, deployment sketch
- ✅ Tier A: North-star metric and guardrail metric explicitly defined
- ✅ Bonus: Cloudairy adaptation notes (critique + fixes applied)

## 🔗 About

**Program:** Futurense × IIT Gandhinagar — PG Diploma in AI-ML, Cohort 1
**Project:** Week 15 Mini-Project — Northwind Support Copilot: Spec & De-risk
**Author:** Aditi Garg
**Date:** 19 June 2026
