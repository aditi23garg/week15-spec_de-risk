# Northwind Support Copilot — Technical Design Document

**Version:** 1.0 | **Date:** 16 June 2026 | **Author:** Aditi Garg

---

## 1. Architecture Overview

The Northwind Support Copilot is a retrieval-augmented generation (RAG) pipeline wrapped in a bounded-action agent loop. The full pipeline, end to end, is:

**Document Ingestion → Chunking → Embedding → Chroma Vector Store → Retriever → Prompt Assembly → LLM (Claude Sonnet) → Grounded Answer with Citations → Bounded Action (Draft Ticket Reply)**

In words: Northwind's internal knowledge base content (policy docs, changelogs, troubleshooting guides) is exported as markdown and ingested by a chunking step that splits each document into retrievable units. Each chunk is embedded into a fixed-length vector and written into a Chroma collection alongside metadata (source filename, chunk index). When an agent asks a question, the same embedding model encodes the query, Chroma's nearest-neighbour search returns the top-k most similar chunks, and those chunks are assembled into a prompt alongside a system instruction and the agent's literal question. The LLM (`claude-sonnet-4-6`) generates an answer constrained to that context. Before the answer reaches the agent, it passes through a citation/faithfulness layer that attaches source references and scores how well-supported the answer is by the retrieved text. Only after that grounded, cited answer is shown does the system optionally offer a second, explicitly-triggered step — the bounded "Draft Ticket Reply" action — which is itself just another LLM call constrained to produce a *suggestion*, never an executed side effect.

The architecture is deliberately layered so that the riskiest component (retrieval quality) is isolated and independently testable — this is exactly what the de-risk spike in `spike/spike.py` exercises before any of the rest of this pipeline is built for real.

---

## 2. Data Contracts — Pydantic Models

All inter-component data in this design is passed as typed Pydantic v2 models, not loose dicts. This is what lets the retrieval layer, the prompt layer, and the action layer be built, tested, and evaluated independently of each other. All eight models below have been instantiated end-to-end in a smoke test (see `design/` history) and import cleanly under Pydantic v2.

```python
from __future__ import annotations
from pydantic import BaseModel
from typing import Optional, Any


class DocumentChunk(BaseModel):
    """A single retrievable unit of text produced by the chunking step."""
    id: str
    source_file: str
    page_number: Optional[int] = None
    chunk_index: int
    text: str
    token_count: int
    embedding_model: str


class RetrievalQuery(BaseModel):
    """What the retriever receives from the orchestration layer."""
    query_text: str
    top_k: int = 3
    filters: Optional[dict[str, Any]] = None
    session_id: str


class RetrievalResult(BaseModel):
    """What the retriever returns: the original query plus the chunks it found."""
    query: RetrievalQuery
    retrieved_chunks: list[DocumentChunk]
    retrieval_latency_ms: float
    model_used: str


class PromptContext(BaseModel):
    """The fully assembled context handed to the LLM call."""
    system_prompt: str
    user_query: str
    context_chunks: list[DocumentChunk]
    prompt_token_count: int


class LLMResponse(BaseModel):
    """The raw response from the LLM provider, before any post-processing."""
    raw_text: str
    finish_reason: str
    input_tokens: int
    output_tokens: int
    latency_ms: float
    model: str


class CitedAnswer(BaseModel):
    """The post-processed, citation-attached, faithfulness-scored answer
    that is actually shown to the agent."""
    answer_text: str
    citations: list[dict[str, Any]]
    faithfulness_score: float
    answer_relevance_score: float
    is_grounded: bool


class TicketDraftAction(BaseModel):
    """The bounded action output. Note there is no 'send' or 'execute'
    method anywhere on this model — it is a suggestion, not a command."""
    trigger: str
    draft_reply: str
    suggested_tags: list[str]
    confidence: float
    requires_human_review: bool


class AgentOutput(BaseModel):
    """The top-level object returned to the UI for a single agent turn."""
    session_id: str
    cited_answer: CitedAnswer
    action_taken: TicketDraftAction | None
    total_latency_ms: float
    total_cost_usd: float
```

---

## 3. Component Choices

| Component | Choice | Justification |
|---|---|---|
| Embedding model (production design target) | `sentence-transformers/all-MiniLM-L6-v2` | 384-dim, fast on CPU, no per-call API cost, well-validated for short support-document retrieval at this corpus size. |
| Embedding model (**this repo's spike, adapted**) | scikit-learn `TfidfVectorizer` + `TruncatedSVD` (384-dim output to match) | **Documented sandbox adaptation.** The execution environment used to build this repository blocks egress to `huggingface.co` (where `sentence-transformers` downloads model weights) and to the official PyTorch CPU wheel host, and the default PyPI `torch` wheel pulls multi-gigabyte CUDA dependencies that are infeasible to install here. TF-IDF + SVD requires no model download, runs fully offline and at zero cost, and still allows a fair, apples-to-apples comparison of the two *chunking* strategies — which is what the spike is actually de-risking. See `FINDINGS.md` and `spike/requirements.txt` for the full adaptation note. The production system should still use `all-MiniLM-L6-v2` (or a comparable hosted/local embedding model) as designed. |
| LLM | `claude-sonnet-4-6` via the Anthropic API | Strong instruction-following and citation-friendly structured output; large context window comfortably fits several retrieved chunks plus system instructions. |
| Vector store | ChromaDB — local `PersistentClient` for the spike; a managed Chroma deployment or `pgvector` for production | Identical client API between local-dev and hosted means the spike's retrieval code does not need to be rewritten to go to production. |
| Chunking | Compared empirically: fixed 512-token chunks (50-token overlap) vs. `RecursiveCharacterTextSplitter` (1500 chars, 150-char overlap) | Rather than assume a chunking strategy, the de-risk spike measures retrieval hit-rate under both and the production default is set by the winner — see `FINDINGS.md`. |
| Reranker (optional Tier B enhancement, not built in v1) | CrossEncoder `ms-marco-MiniLM-L-6-v2` | Cheap second-pass reranking, held in reserve to push Retrieval Hit-Rate (KPI 3) above target if the initial measurement falls short. |

---

## 4. Bounded Action: Draft Ticket Reply

**Trigger condition.** The action only fires when an agent has already received a `CitedAnswer` with `is_grounded = True` and then explicitly clicks "Draft Reply." It never fires automatically or silently as a side effect of a question being asked.

**Input schema.** The action consumes the existing `CitedAnswer` plus minimal ticket metadata (customer name, ticket ID) and produces a `TicketDraftAction`: `trigger`, `draft_reply`, `suggested_tags`, `confidence`, `requires_human_review`.

**How it plugs into the agent loop.** The Q&A loop (steps 1 through "Grounded Answer with Citations" in Section 1) is always the first step and stands alone as a complete, useful feature. "Draft Ticket Reply" is a second, optional LLM call layered on top, reusing the same retrieved context so the drafted reply cites the same sources the agent already saw and trusted.

**Guardrails — what it cannot do.** The action has no execution capability: it cannot call the ticketing system's "send reply" endpoint, cannot change ticket status, tags, or assignment, and cannot trigger any outbound customer communication. The component is architecturally incapable of this — the orchestration layer simply never grants the LLM-calling service an API credential scoped to write operations on the ticketing system. The only thing `TicketDraftAction` can do is render text into an editable box in the agent's UI.

**Human-in-the-loop step.** `requires_human_review` is forced to `True` whenever confidence is below 0.75 or the output-side PII scanner (Section 6) flags anything in the draft text. Regardless of that flag, every draft requires the agent to manually review, optionally edit, and click "Send" through Northwind's existing reply pathway — the same pathway used for a fully manual reply today. The system never has standing permission to skip this step.

---

## 5. Tier B — Metric Tree

```
                    Handle-Time Reduction  (KPI 6 — North-Star, Business-facing)
                                   |
        --------------------------+-----------------------------------+
        |                         |                                   |
 Retrieval Hit-Rate     Groundedness / Faithfulness            Answer Relevance
     (KPI 3)                     (KPI 1 — Guardrail)                (KPI 2)
        |                         |                                   |
 Correct chunks reach    Agent trusts the answer enough        Agent doesn't need to
 the LLM in the first    to use it without rewriting it          reformulate the question
 place                   from scratch                            or search again
        \                         |                                   /
         \________________________|__________________________________/
                                   |
                       Agent actually accepts and uses
                          the copilot's output
                                   |
                    Fewer manual KB searches, fewer
                  "what's the right answer to X" pings
                       to a senior teammate, faster
                              average reply
                                   |
                       Lower average ticket handle time
                                   |
                                   |
                     p95 Latency (KPI 4) gates whether using
                     the copilot is *faster* than not using it
                                   |
                Cost Per Resolved Query (KPI 5) gates whether
                running this at scale is economically sustainable
```

Reading the tree top-down: Handle-Time Reduction is the one business outcome this whole project exists to move. It only happens if agents actually *use and trust* the copilot's output, which is gated by Hit-Rate, Faithfulness, and Relevance. Even a trustworthy answer only helps if it arrives faster than a manual lookup would (Latency), and the whole thing only survives a budget review if it's affordable at the query volumes support orgs actually generate (Cost).

---

## 6. Tier A — Non-Functional Plan

### Cost Model

Cost at **1,000 queries/day** (≈ 30,000 queries/month), using illustrative LLM token rates — these should be reconfirmed against the current Anthropic pricing page before committing a real budget, since list prices change over time:

| Cost Component | Daily (1,000 q/day) | Monthly (~30,000 q/month) | Basis |
|---|---|---|---|
| LLM input tokens | $5.25 | $157.50 | ~1,750 avg input tokens/query (system prompt + ~3 retrieved chunks + question) × an illustrative $3/M-token input rate |
| LLM output tokens | $4.50 | $135.00 | ~300 avg output tokens/query (answer, plus an occasional draft reply) × an illustrative $15/M-token output rate |
| Embedding | ~$0.01 | ~$0.30 | Local `sentence-transformers` inference is compute-bound, not metered per call; modeled here as a negligible add-on to the compute line rather than a separate API bill |
| Chroma hosting | $1.00 | $30.00 | A small self-hosted or managed vector-DB instance; driven by corpus *size*, not query *volume*, at this scale |
| Orchestration compute | $0.83 | $25.00 | A small always-on FastAPI service; mostly idle at 1,000 queries/day |
| **Total** | **~$11.59** | **~$347.80** | |

At an assumed ~90% query resolution rate (consistent with the Faithfulness ≥ 0.85 bar used in KPI 5's own definition), that's roughly 27,000 resolved queries/month, putting **cost per resolved query at ≈ $0.0129** — under the $0.015 target and well clear of the $0.035 do-not-ship floor in PRD KPI 5.

### PII / Privacy Handling

PII handling happens at two separate points, both *before* anything reaches the vector store or the LLM:

1. **Ingestion-side scrub.** Before any document is chunked or embedded, it passes through a regex + lightweight named-entity scrubber that detects email addresses, phone numbers, account-number-like digit sequences, and person names, replacing each match with a typed placeholder (e.g., `[EMAIL_REDACTED]`). This guarantees the vector store itself never holds raw customer PII pulled from source documents, satisfying the PRD's "no PII stored in vector store" non-functional requirement directly.
2. **Query-side scrub.** Live agent questions are scanned with the same pattern set before being sent to the LLM, because agents sometimes paste a customer's literal complaint — which may contain that customer's name or email — directly into the question box. The scrubbed version is what's sent; the scrubber result is also what's logged, so logs never accumulate raw PII either.

This reduces, but does not eliminate, the risk of PII appearing in a response (see Risk #5 in the Risk Register and the failure-mode table below) — pattern-based detection has false negatives, which is why an output-side check exists as a second line of defense rather than relying on ingestion-side scrubbing alone.

### Failure Mode Table

| Failure Mode | Detection | System Response | Human Escalation? |
|---|---|---|---|
| Retrieval miss (Hit-Rate breach) | Rolling hit-rate sampled against a held-out labelled set; alert if it drops below the 0.75 do-not-ship floor | Show a "low confidence" badge, suppress the Draft Reply action, prompt the agent to search manually | Yes — manager paged if the drop sustains over 1 hour |
| Out-of-scope question | Retrieved chunks fall below a minimum similarity-score threshold | Return an explicit "I don't have information on this" message rather than guessing | No — agent simply proceeds without the copilot for that ticket |
| Tool failure (LLM timeout / 5xx) | Request exceeds an 8-second timeout, or the Anthropic API returns a non-2xx | Retry once with backoff, then fail gracefully to "Copilot unavailable, try again shortly" | Auto-retry only, unless failure rate exceeds 5% over 15 minutes — then page Engineering on-call |
| Corpus drift (stale docs) | A document's `last_updated` metadata exceeds a configurable staleness threshold (default 120 days) | Answers sourced from a stale document get an appended "this source may be outdated — verify before relying on it" notice | Yes — flagged to the content owner for review |
| PII leak attempt | An output-side scanner (same pattern set as ingestion) runs on every LLM response before display | Block display of that response, log the incident, return a generic fallback message instead | Yes — immediate alert to Security/Compliance |

### Deployment & Re-index Sketch

**Where it runs.** The orchestration layer (the FastAPI service that assembles prompts and calls the LLM) runs on a small, always-on compute service such as AWS Fargate. Chroma's local-persistence model and connection-pooling behavior favor a co-located or managed vector-store endpoint over a fully stateless function — so Lambda is a reasonable fit for the orchestration API itself, but the vector store runs as a small dedicated service (a managed Chroma deployment, or self-hosted on a small EC2 instance) rather than inside the same ephemeral function.

**How a new document gets indexed.** A content owner updates or adds a document → a webhook (or scheduled poll, for systems without webhook support) lands the changed file in an S3 bucket → an S3-trigger Lambda picks it up → runs it through the PII-scrub, chunking, and embedding pipeline → upserts the resulting vectors into the appropriate Chroma collection, keyed by source filename so a re-upload of the same document replaces its old chunks rather than duplicating them.

**Refresh cadence.** A nightly batch job re-embeds any document whose `last_updated` timestamp changed since the previous run — cheap, since most documents don't change most nights. The webhook path above additionally supports a same-day refresh for urgent changes (e.g., an SLA update that needs to be reflected immediately) without waiting for the nightly batch.

---

## 7. Tier A — North-Star Metric and Guardrail Metric

**North-star: Handle-Time Reduction (KPI 6).** This is the one metric that directly represents the business value the system exists to create, and every other KPI in this PRD is an upstream lever on it, as shown in the metric tree in Section 5. A copilot that scores well on every quality metric but fails to move handle time has not justified its own existence — this metric keeps the team honest about that.

**Guardrail: Groundedness / Faithfulness (KPI 1), do-not-ship floor 0.80, enforced as a live production gate, not just a launch check.** Handle-Time Reduction is easy to "win" in the wrong way: an agent who blindly trusts and pastes ungrounded answers will resolve tickets faster right up until a hallucinated policy detail damages a customer relationship or creates a compliance incident. If live faithfulness sampling drops below 0.80 in production, the defined system response is to automatically disable the Draft Ticket Reply action fleet-wide — falling back to Q&A-with-citations only, which carries materially lower risk — and to page the on-call engineer, rather than allow a fast-but-wrong system to keep operating unattended.
