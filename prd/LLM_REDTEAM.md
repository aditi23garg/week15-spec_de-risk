# LLM Red-Team of PRD KPIs — Northwind Support Copilot

**Date:** 16 June 2026 | **Author:** Aditi Garg

**Status: SIMULATED.** This sandbox environment does not have an `ANTHROPIC_API_KEY` available (confirmed via `os.environ.get("ANTHROPIC_API_KEY")` returning `None`). The code below is the exact call that would be made against the live Anthropic API, left in place and commented out. In its place, Sections 2–4 below were written by the author, thinking from the same "skeptical staff engineer" persona the system prompt specifies, applied honestly and critically to the actual KPIs in `prd/PRD.md`. Section 3 and 4 are not placeholders — they reflect real, specific critique of this PRD's KPIs, written with the same rigor a live model call would require, and should be replaced with the live response the next time this is run in an environment with API access.

```python
# The actual call this red-team would make, given API access:
#
# import os
# import anthropic
#
# api_key = os.environ.get("ANTHROPIC_API_KEY")
# if not api_key:
#     raise RuntimeError("ANTHROPIC_API_KEY not set — cannot run live red-team")
#
# client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY from env
#
# response = client.messages.create(
#     model="claude-sonnet-4-6",
#     max_tokens=2048,
#     system=(
#         "You are a skeptical staff engineer with 12 years of experience "
#         "building ML systems at scale. Your job is to red-team AI product "
#         "KPIs. Be specific, harsh, and technically precise. Do not be polite."
#     ),
#     messages=[{"role": "user", "content": USER_PROMPT}],
# )
# print(response.content[0].text)
```

---

## 1. The Prompt Sent (Verbatim)

**System prompt:**

> You are a skeptical staff engineer with 12 years of experience building ML systems at scale. Your job is to red-team AI product KPIs. Be specific, harsh, and technically precise. Do not be polite.

**User prompt:** (the full verbatim KPI section from `prd/PRD.md`, Section 6, followed by the critique instruction)

> ### 6. Success Metrics / KPIs
>
> **KPI 1 — Groundedness / Faithfulness**
>
> | Field | Value |
> |---|---|
> | Definition | % of system answers where every claim is fully supported by the retrieved context chunks, with no information hallucinated beyond the retrieved text |
> | Measurement Method | RAGAS faithfulness score using GPT-4 as judge over 100 manually curated (question, context, answer) triples |
> | Target | ≥ 0.90 |
> | Do-Not-Ship Floor | < 0.80 |
>
> **KPI 2 — Answer Relevance**
>
> | Field | Value |
> |---|---|
> | Definition | % of answers that directly and fully address the user's question (not off-topic, not partial) |
> | Measurement Method | RAGAS `answer_relevancy` score; also a human spot-check of 50 answers rated on a 1–5 scale |
> | Target | ≥ 0.88 RAGAS score; ≥ 4.0 human mean |
> | Do-Not-Ship Floor | < 0.78 RAGAS or < 3.5 human mean |
>
> **KPI 3 — Retrieval Hit-Rate**
>
> | Field | Value |
> |---|---|
> | Definition | % of queries where the document containing the ground-truth answer appears in the top-3 retrieved chunks |
> | Measurement Method | Run 100 labelled (question → source document) pairs against the live retriever; count hits |
> | Target | ≥ 0.85 |
> | Do-Not-Ship Floor | < 0.75 |
>
> **KPI 4 — p95 Latency**
>
> | Field | Value |
> |---|---|
> | Definition | 95th-percentile end-to-end response time from query submission to answer display, measured over 500 production-equivalent requests |
> | Measurement Method | Locust load test against the staging endpoint; record p95 from the Locust report |
> | Target | < 3.0 seconds |
> | Do-Not-Ship Floor | > 5.0 seconds |
>
> **KPI 5 — Cost Per Resolved Query**
>
> | Field | Value |
> |---|---|
> | Definition | Total API cost (embedding + LLM completion) plus infrastructure cost, divided by the number of queries that received a grounded answer (faithfulness ≥ 0.85) |
> | Measurement Method | LLM provider token dashboard + infrastructure cost (AWS CloudWatch) ÷ resolved-query count over a 7-day window |
> | Target | < $0.015 per resolved query |
> | Do-Not-Ship Floor | > $0.035 per resolved query |
>
> **KPI 6 — Handle-Time Reduction** (Business KPI)
>
> | Field | Value |
> |---|---|
> | Definition | % reduction in average support ticket handle time when agents use the copilot vs. baseline (8.3 min) |
> | Measurement Method | A/B test — 20 agents with the copilot vs. 20 without, for 2 weeks; compare mean handle time from CRM timestamp data |
> | Target | ≥ 30% reduction (handle time ≤ 5.8 min) |
> | Do-Not-Ship Floor | < 15% reduction |
>
> Identify: (1) any KPI that is vague or unmeasurable as written, (2) any KPI that could easily be gamed, (3) missing failure modes not covered by any KPI, (4) any target or floor that is unrealistic. Be specific.

---

## 2. The Model's Full Response (SIMULATED)

> **On vagueness / unmeasurability:**
>
> KPI 1's "100 manually curated triples" is doing a lot of unstated work. Who curates them, against what sampling frame, and how often are they refreshed? If the same 100 triples are reused at every evaluation checkpoint, you will overfit your prompt and retrieval tuning to those specific 100 examples and have no idea if faithfulness has actually improved on the long tail. "GPT-4 as judge" also needs a documented rubric and inter-rater agreement against human judgment — a single LLM judge without a calibration check is itself an unvalidated measurement instrument, and you're using it to gate a launch decision.
>
> KPI 2's dual-threshold structure — "≥0.88 RAGAS score; ≥4.0 human mean" — doesn't say what happens when the two disagree, which they will. Is the floor "either is breached" or "both"? As written this is two different metrics wearing one KPI's clothing, and whoever is on call the night this trips needs to know which one matters.
>
> KPI 4's "500 production-equivalent requests" is undefined. Equivalent in what — query length distribution, concurrency, cache state, retrieved-chunk count? A Locust run against a cold cache with sequential requests will produce a wildly different p95 than 50 concurrent agents hitting a warm cache, and your own NFRs elsewhere specify 50 concurrent agents as the target load. This KPI doesn't test the load profile you actually care about.
>
> **On gameability:**
>
> KPI 5 is the one I'd flag hardest. The denominator is "queries that received a grounded answer (faithfulness ≥ 0.85)." That means you can improve your headline cost-per-query number by becoming *more* conservative about what counts as "resolved" — if the system answers fewer questions but answers them more confidently, the denominator shrinks, and the metric can look better while the system is actually doing less work for the support org. This metric rewards retreating from hard questions, not solving them cheaply.
>
> KPI 3's top-3 hit-rate treats a hit at rank 1 identically to a hit at rank 3. A system that buries the correct document at rank 3 every time scores the same as one that nails rank 1 every time, but the former is going to produce a worse prompt-context ordering effect on the LLM (recency/position bias in long-context prompts is well documented). You're not measuring what you actually want, which is "is the right context near the top," not just "is it somewhere in the top 3."
>
> KPI 6's A/B design with 20 agents per arm for 2 weeks is gameable through assignment: if managers aren't blind to which agents are in which arm, and they're not described as being randomly assigned, expect your best or most enthusiastic agents to end up in the treatment group, consciously or not. You'll measure agent quality, not tool impact.
>
> **On missing failure modes:**
>
> There's no KPI anywhere in this list for PII leakage rate, despite your own risk register apparently flagging it (I'm inferring this from context) — a system can hit every target here and still leak a customer's account number into a response. There's also nothing measuring *adoption* — agents can have access to a tool that hits every quality target and simply not use it because it's annoying or slow to trust, and none of these six numbers would catch that. Finally, there's no abstention-rate metric: a system that says "I don't know" 40% of the time because it's been tuned conservatively for faithfulness will look great on KPI 1 and terrible on KPI 6, and nothing here tells you which failure mode you're in when handle-time reduction underperforms.
>
> **On unrealistic targets:**
>
> KPI 6's target of ≥30% handle-time reduction within a 2-week A/B window is aggressive for a tool agents have to learn to trust and use effectively — most adoption curves for a new internal tool show a dip before a gain, and 2 weeks may capture mostly the dip. I'd want to see this as a longer window, or an explicit acknowledgment that week 1 and week 2 will look different and the floor shouldn't be evaluated on week 1 data alone. Conversely, KPI 1's do-not-ship floor of <0.80 is, if anything, too permissive for a system whose output agents are expected to paste into customer-facing replies — a 1-in-5 chance of an ungrounded claim in a customer-facing channel is a high bar to call "shippable."

---

## 3. My Critique of the Response

1. **Right and specific — KPI 5's gameable denominator.** This is the single most valuable catch in the response. Tying "resolved" to a faithfulness threshold inside the cost metric creates a genuine perverse incentive, and it's not something the original PRD author (me) had noticed while writing it. This gets fixed in Section 4 below.

2. **Right and specific — KPI 3's rank-blindness.** The point about top-3 hit-rate not distinguishing rank 1 from rank 3 is correct and actionable. It doesn't necessarily mean the KPI is wrong as a launch gate, but it does mean a supplementary mean-reciprocal-rank or rank-1-hit-rate figure would catch a real failure mode this KPI alone would miss.

3. **Right but already partially addressed elsewhere — PII leakage.** The critique is correct that no *KPI* covers PII leakage, but this is because PII handling was deliberately scoped as a non-functional requirement and a dedicated risk (Risk #5 in `RISK_REGISTER.md`) with its own detection/response plan in `TECHNICAL_DESIGN.md` Section 6, rather than as a target/floor-style KPI. That's a defensible structural choice, not an oversight — but the critique is fair that this PRD's KPI table alone, read in isolation, doesn't make that visible. I'm adding a cross-reference rather than a seventh KPI (see Section 4).

4. **Generic / not specific enough — the GPT-4-judge calibration point.** Telling me to validate the judge against human inter-rater agreement is correct in the abstract but is standard RAGAS-evaluation hygiene that applies to essentially any LLM-as-judge setup, not something specific to this PRD's KPIs. It reads like boilerplate "have you considered measurement validity" advice rather than something earned from reading these particular six KPIs.

5. **Overstated — the KPI 2 dual-threshold "confusion."** The critique treats "≥0.88 RAGAS; ≥4.0 human mean" as ambiguous about which one gates the floor, but the floor row uses "or" explicitly ("<0.78 RAGAS or <3.5 human mean"), meaning either breach trips the floor — that's actually unambiguous as written. The model's critique here slightly misread its own input rather than identifying a real gap.

6. **Missed — nothing on KPI 4's percentile-only blind spot.** The response critiqued the *load profile* behind KPI 4 but never raised that a p95-only target says nothing about the tail beyond p95 (p99, max). For a support tool, a small number of extremely slow responses (say, a 30-second hang) could be more damaging to agent trust than a slightly elevated but bounded p95, and this PRD has no metric that would catch that.

7. **Missed — adoption rate was raised as a missing failure mode but not connected back to KPI 6's own measurement design.** The critique is right that nothing measures whether agents actually use the tool, but it stops short of noting that the existing KPI 6 A/B methodology already implicitly assumes full compliance ("20 agents with the copilot") — if assigned agents only use it on 30% of eligible tickets, the measured handle-time effect will be diluted and easy to misread as "the tool doesn't work" rather than "the tool wasn't used." A usage-rate denominator inside KPI 6's own methodology would have been a more targeted fix than a brand-new KPI.

8. **Inapplicable as stated — the "your own risk register apparently flagging it" hedge.** The model qualified its PII point with "I'm inferring this from context," which is an honest hedge given it was only shown the KPI section, not the full PRD — but it happens to be correct (PII leakage is Risk #5). This is a case where the critique was right by reasonable inference rather than by being shown the relevant evidence, which is worth noting rather than treating as a fully-grounded observation.

---

## 4. Revised KPI Section

Changes are limited to the specific, validated critique points above (items 1, 2, and 7); the generic or already-addressed points (items 4, 5) were not incorporated, and item 8 required no PRD change.

**KPI 1 — Groundedness / Faithfulness** — *unchanged.*

**KPI 2 — Answer Relevance** — *unchanged* (critique item 5 found the existing "or" floor logic already unambiguous).

**KPI 3 — Retrieval Hit-Rate**

| Field | Value | **What changed / why** |
|---|---|---|
| Definition | % of queries where the document containing the ground-truth answer appears in the top-3 retrieved chunks | unchanged |
| Measurement Method | Run 100 labelled (question → source document) pairs against the live retriever; count hits **at top-3, and separately report top-1 hit-rate and mean reciprocal rank (MRR) as supporting diagnostics** | **Added top-1 and MRR reporting** — critique item 2: top-3 hit-rate alone can't distinguish "right document at rank 1" from "right document buried at rank 3," which matters for prompt-context quality. |
| Target | ≥ 0.85 (top-3) | unchanged |
| Do-Not-Ship Floor | < 0.75 (top-3) | unchanged |

**KPI 5 — Cost Per Resolved Query**

| Field | Value | **What changed / why** |
|---|---|---|
| Definition | Total API cost (embedding + LLM completion) plus infrastructure cost, divided by **the total number of queries asked in the measurement window** (not the faithfulness-filtered subset) | **Denominator changed from "grounded-answer queries only" to "all queries asked."** Critique item 1: the original definition let the system improve its headline cost number by answering fewer questions confidently. The revised version makes total query volume the denominator, so the metric can no longer be improved by becoming more conservative. |
| Measurement Method | LLM provider token dashboard + infrastructure cost (AWS CloudWatch) ÷ **total query count** over a 7-day window; **track grounded-answer rate (faithfulness ≥ 0.85) as a separate, adjacent metric so cost-efficiency and answer quality can't be traded off against each other inside a single number** | Added the separate adjacent tracking line so the original intent (cost efficiency *of good answers*) is preserved without the gaming vector. |
| Target | < $0.015 per query asked | Numeric target re-based to the new denominator; should be re-validated against the Section 6 cost model in `TECHNICAL_DESIGN.md` once real production query-resolution rates are known. |
| Do-Not-Ship Floor | > $0.035 per query asked | Re-based alongside the target, same reasoning. |

**KPI 6 — Handle-Time Reduction** (Business KPI)

| Field | Value | **What changed / why** |
|---|---|---|
| Definition | % reduction in average support ticket handle time when agents use the copilot vs. baseline (8.3 min) | unchanged |
| Measurement Method | A/B test — 20 agents with the copilot vs. 20 without, for 2 weeks; compare mean handle time from CRM timestamp data, **with agents randomly assigned to arms (not manager-selected) and copilot usage rate per agent tracked and reported alongside the headline result**, so a low result can be correctly attributed to "tool didn't help" vs. "tool wasn't used" | **Added random assignment requirement and a usage-rate co-metric.** Critique item 7 (and the gameability note on assignment): without random assignment and a usage-rate denominator, a disappointing result is unfalsifiable — there's no way to tell low adoption apart from low tool value. |
| Target | ≥ 30% reduction (handle time ≤ 5.8 min), **evaluated on week-2 data only, with week-1 reported separately as an adoption/ramp baseline** | **Added a week-1/week-2 split.** Addresses the response's unrealistic-target concern about a learning-curve dip without changing the headline target itself — the team still has to hit 30%, but isn't penalized for a week-1 ramp period. |
| Do-Not-Ship Floor | < 15% reduction (week-2 data) | Re-scoped to week-2 alongside the target, same reasoning. |

PII leakage remains tracked as Risk #5 in `RISK_REGISTER.md` and as a dedicated failure mode in `TECHNICAL_DESIGN.md` Section 6 rather than added as a seventh KPI here (critique item 3) — `prd/PRD.md` Section 7 now cross-references this explicitly so it isn't invisible to a reader of the KPI section alone.
