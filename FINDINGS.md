# FINDINGS.md — Northwind Support Copilot De-risk Spike

**Date:** 16 June 2026 | **Author:** Aditi Garg

---

## What Was Tested

This spike directly tests Risk #1 from `design/RISK_REGISTER.md` — the riskiest assumption underlying the entire Support Copilot proposal: that a retriever built on the Northwind knowledge base can reliably surface the correct source document for a real support question. If retrieval fails silently, no amount of LLM quality downstream can fix it — the model would simply generate a fluent, confident answer from the wrong material.

Two chunking strategies were compared head-to-head under identical embedding and retrieval conditions:

- **Strategy A — Fixed token-window chunking:** 512-token chunks with 50-token overlap, using a word-count approximation (tokens ≈ words × 1.3).
- **Strategy B — Recursive character-based chunking:** `RecursiveCharacterTextSplitter(chunk_size=1500, chunk_overlap=150)`, which splits on paragraph and sentence boundaries before falling back to raw characters.

Each strategy's chunks were embedded and stored in a separate ChromaDB collection (`northwind_fixed_chunking`, `northwind_recursive_chunking`), then queried with 10 hand-labelled questions, each mapped to exactly one ground-truth source document. A retrieval was scored a "hit" if the ground-truth document appeared anywhere in the top-3 results.

**Embedding method note:** the spike uses scikit-learn TF-IDF + TruncatedSVD rather than `sentence-transformers/all-MiniLM-L6-v2` as originally specified. The sandbox this project was built in blocks egress to `huggingface.co` (where the model weights are hosted) and cannot install the full `torch` CUDA stack that `sentence-transformers` depends on without exceeding the environment's feasible install size. TF-IDF + SVD is fully offline, free, and requires no model download — consistent with the "free tools only" constraint on this project — and it still allows a fair, apples-to-apples comparison of the two **chunking** strategies, which is what this spike actually exists to de-risk. This substitution is documented in `design/TECHNICAL_DESIGN.md` (Section 3) and `spike/requirements.txt`. It is a real limitation worth naming directly: TF-IDF is a lexical (keyword-overlap) method, not a semantic embedding, so it will systematically reward queries that share literal vocabulary with their source document and may understate how a true neural embedding would perform on paraphrased or vocabulary-mismatched questions. See "Confidence Assessment" below for what this does and does not let us conclude.

## Corpus Used

All 20 Northwind knowledge-base documents in `spike/corpus/`:

1. `01_product_overview.md`
2. `02_billing_plans.md`
3. `03_subscription_changes.md`
4. `04_data_privacy_gdpr.md`
5. `05_sla_uptime.md`
6. `06_api_auth_rate_limits.md`
7. `07_roles_permissions.md`
8. `08_onboarding_checklist.md`
9. `09_troubleshooting_login_sso.md`
10. `10_troubleshooting_dashboard_performance.md`
11. `11_troubleshooting_webhooks.md`
12. `12_integrations_guide.md`
13. `13_changelog_v2.0.md`
14. `14_changelog_v2.5.md`
15. `15_changelog_v3.0.md`
16. `16_security_whitepaper.md`
17. `17_cancellation_refund_policy.md`
18. `18_support_escalation_workflow.md`
19. `19_custom_domain_whitelabel.md`
20. `20_release_notes_v3.md`

## Spike Results — Fixed Chunking (512 tokens / 50-token overlap, 29 chunks)

| ID | Question | Ground Truth | Top-3 Sources | Hit? | Latency (ms) |
|---|---|---|---|---|---|
| Q01 | What are the different billing plans available and their monthly prices? | `02_billing_plans.md` | 02_billing_plans.md; 17_cancellation_refund_policy.md; 03_subscription_changes.md | ✅ | 10.70 |
| Q02 | How do I upgrade my subscription from the Starter plan to the Professional plan? | `03_subscription_changes.md` | 03_subscription_changes.md; 02_billing_plans.md; 03_subscription_changes.md | ✅ | 0.47 |
| Q03 | What is Northwind's SLA uptime guarantee and what compensation is offered for downtime? | `05_sla_uptime.md` | 05_sla_uptime.md; 01_product_overview.md; 18_support_escalation_workflow.md | ✅ | 0.93 |
| Q04 | How do I authenticate API requests and what are the rate limits per tier? | `06_api_auth_rate_limits.md` | 06_api_auth_rate_limits.md; 02_billing_plans.md; 18_support_escalation_workflow.md | ✅ | 1.36 |
| Q05 | What permissions does the Agent role have compared to the Admin role? | `07_roles_permissions.md` | 07_roles_permissions.md; 08_onboarding_checklist.md; 08_onboarding_checklist.md | ✅ | 1.24 |
| Q06 | How do I set up a new support agent in Northwind during onboarding? | `08_onboarding_checklist.md` | 08_onboarding_checklist.md; 01_product_overview.md; 07_roles_permissions.md | ✅ | 2.18 |
| Q07 | What should I do if a customer reports that webhooks are not being delivered? | `11_troubleshooting_webhooks.md` | 11_troubleshooting_webhooks.md; 03_subscription_changes.md; 11_troubleshooting_webhooks.md | ✅ | 1.25 |
| Q08 | How does Northwind handle GDPR data deletion requests? | `04_data_privacy_gdpr.md` | 04_data_privacy_gdpr.md; 04_data_privacy_gdpr.md; 16_security_whitepaper.md | ✅ | 1.29 |
| Q09 | What were the breaking changes introduced in Northwind v2.0? | `13_changelog_v2.0.md` | 13_changelog_v2.0.md; 14_changelog_v2.5.md; 01_product_overview.md | ✅ | 1.18 |
| Q10 | How long does a refund take to process after a cancellation? | `17_cancellation_refund_policy.md` | 17_cancellation_refund_policy.md; 04_data_privacy_gdpr.md; 17_cancellation_refund_policy.md | ✅ | 1.24 |

**Hit rate: 10/10 = 100%. Average latency: 2.184ms.**

## Spike Results — Recursive Chunking (1500 chars / 150-char overlap, 46 chunks)

| ID | Question | Ground Truth | Top-3 Sources | Hit? | Latency (ms) |
|---|---|---|---|---|---|
| Q01 | What are the different billing plans available and their monthly prices? | `02_billing_plans.md` | 02_billing_plans.md; 17_cancellation_refund_policy.md; 03_subscription_changes.md | ✅ | 3.89 |
| Q02 | How do I upgrade my subscription from the Starter plan to the Professional plan? | `03_subscription_changes.md` | 03_subscription_changes.md; 03_subscription_changes.md; 02_billing_plans.md | ✅ | 1.23 |
| Q03 | What is Northwind's SLA uptime guarantee and what compensation is offered for downtime? | `05_sla_uptime.md` | 05_sla_uptime.md; 05_sla_uptime.md; 01_product_overview.md | ✅ | 1.10 |
| Q04 | How do I authenticate API requests and what are the rate limits per tier? | `06_api_auth_rate_limits.md` | 06_api_auth_rate_limits.md; 18_support_escalation_workflow.md; 18_support_escalation_workflow.md | ✅ | 1.23 |
| Q05 | What permissions does the Agent role have compared to the Admin role? | `07_roles_permissions.md` | 07_roles_permissions.md; 07_roles_permissions.md; 08_onboarding_checklist.md | ✅ | 1.30 |
| Q06 | How do I set up a new support agent in Northwind during onboarding? | `08_onboarding_checklist.md` | 08_onboarding_checklist.md; 08_onboarding_checklist.md; 07_roles_permissions.md | ✅ | 1.77 |
| Q07 | What should I do if a customer reports that webhooks are not being delivered? | `11_troubleshooting_webhooks.md` | 11_troubleshooting_webhooks.md; 11_troubleshooting_webhooks.md; 11_troubleshooting_webhooks.md | ✅ | 1.64 |
| Q08 | How does Northwind handle GDPR data deletion requests? | `04_data_privacy_gdpr.md` | 04_data_privacy_gdpr.md; 04_data_privacy_gdpr.md; 16_security_whitepaper.md | ✅ | 1.03 |
| Q09 | What were the breaking changes introduced in Northwind v2.0? | `13_changelog_v2.0.md` | 13_changelog_v2.0.md; 14_changelog_v2.5.md; 01_product_overview.md | ✅ | 1.25 |
| Q10 | How long does a refund take to process after a cancellation? | `17_cancellation_refund_policy.md` | 17_cancellation_refund_policy.md; 17_cancellation_refund_policy.md; 04_data_privacy_gdpr.md | ✅ | 1.15 |

**Hit rate: 10/10 = 100%. Average latency: 1.559ms.**

## Chunking Strategy Comparison

| Strategy | # Chunks | Hit Rate | Avg Latency (ms) | Verdict |
|---|---|---|---|---|
| Fixed (512 tok / 50 overlap) | 29 | 100% | 2.184 | Tie on quality, slower |
| Recursive (1500 char / 150 overlap) | 46 | 100% | 1.559 | Tie on quality, ~29% faster |

Both strategies achieved a perfect 10/10 hit-rate, so quality is not the deciding factor here. Recursive chunking produced roughly 1.6× as many chunks (46 vs. 29) from the same 20-document corpus, and queries against it ran about 29% faster on average in this spike. With retrieval quality tied, **recursive chunking is the recommended production default** on the latency tie-breaker. Note that this latency reading reflects the specific embedding substitute and corpus size used here, not necessarily what would hold at production scale or with a different embedding model — it should be re-validated once the production embedding model is in place.

## Hit-Rate Observation

A 100% hit-rate across both strategies is a strong result, but it should be read with appropriate caution rather than as proof the production system will perform this well. Three factors likely inflate this number relative to a real production deployment: (1) the corpus is small and topically well-separated — 20 documents, each covering a distinct topic with little overlap, which is an easier retrieval problem than a corpus with hundreds of overlapping documents; (2) the test questions were written by the same person who wrote the corpus, and largely reuse vocabulary that appears directly in the source document, which especially favors a lexical method like TF-IDF; and (3) only 10 questions were tested, which is too small a sample to rule out an underlying hit-rate below the 85% PRD target with statistical confidence — a single additional miss would drop the result to 90%, and the confidence interval on n=10 is wide.

## Confidence Assessment

**This spike modestly raises confidence in the riskiest assumption, but only conditionally.** It demonstrates that, on a well-separated 20-document corpus with non-adversarial questions, both candidate chunking strategies are capable of perfect retrieval — there is nothing structurally broken about the retrieve-then-generate approach for this kind of content. That is a genuinely useful result: it rules out the worst-case failure mode (retrieval being fundamentally too noisy to be usable here).

It does **not** raise confidence as much as a 100% number might suggest at face value, for the reasons above — small corpus, vocabulary-aligned test questions, lexical (not semantic) embeddings, and a small test set. The real open question the spike could not test is how retrieval holds up against (a) a much larger and more overlapping production corpus, (b) genuinely paraphrased agent questions that don't share vocabulary with the source document, and (c) a true neural embedding model. All three of those make the retrieval problem harder than what was measured here. Risk #1 should stay open and tracked, not be closed, until a Week 16 build re-runs this evaluation with `sentence-transformers/all-MiniLM-L6-v2` (or equivalent) and a larger, paraphrase-inclusive question set.

## Recommendations for Next Week's Build

Adopt recursive character-based chunking (1500 chars / 150-char overlap) as the default chunking strategy, since it matched fixed-window chunking on quality while running faster and is also simpler to reason about (it doesn't depend on a token-count approximation). Replace the TF-IDF/SVD embedding substitute with the originally-designed `sentence-transformers/all-MiniLM-L6-v2` model as soon as the build environment has model-hub access, and re-run this exact evaluation before trusting the hit-rate number for planning purposes. Expand the test set from 10 to at least 30–50 labelled questions, deliberately including paraphrased questions that do not reuse the source document's exact vocabulary, to get a more realistic read on KPI 3 (Retrieval Hit-Rate) before the Week 16 build commits to an architecture. Finally, build the corpus for that larger test against a more production-realistic document set — more documents, including some with topical overlap — since the current 20-document corpus is easier to retrieve against than Northwind's real knowledge base is likely to be.
