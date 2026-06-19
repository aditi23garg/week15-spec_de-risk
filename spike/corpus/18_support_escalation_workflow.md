# Support Ticket Escalation Workflow

Doc ID: KB-1018 · Last updated: 12 Mar 2026

## Escalation Tiers

Northwind's own internal support team (the people who staff Northwind Helpdesk for OUR customers) uses a three-tier escalation model:

- **Tier 1 (Agent):** Handles the large majority of tickets — billing questions, how-to questions, basic troubleshooting using the knowledge base.
- **Tier 2 (Senior Agent / Team Lead):** Handles tickets an Agent flags as "needs senior review" — ambiguous policy questions, frustrated/at-risk customers, or anything touching account-level configuration the Agent isn't confident about.
- **Tier 3 (Platform Engineering on-call):** Reserved for suspected platform bugs, suspected security issues, or anything requiring direct database/infrastructure access.

## When to Escalate to Tier 2

Escalate to a Team Lead when: the customer explicitly asks for a manager, the ticket has been reopened twice already, or the policy answer isn't clearly covered by an existing KB article. Do not escalate simply because a question is long — escalate because it's ambiguous or high-risk.

## When to Escalate to Tier 3

Escalate directly to Platform Engineering on-call (via the #escalations Slack channel) only when there's a suspected bug, outage, or security concern — see KB-1009 for the specific data points required before escalating an SSO issue, and KB-1011 for the data points required before escalating a webhook delivery issue. Escalating without those data points typically gets bounced back with a request for more information, which slows resolution.

## SLA Targets by Tier (Internal — not the customer-facing SLA in KB-1005)

| Tier | First Response Target | Resolution Target |
|---|---|---|
| Tier 1 | 1 hour | 8 business hours |
| Tier 2 | 2 hours (after escalation) | 1 business day |
| Tier 3 | 30 minutes (after escalation) | Varies by severity |

These internal targets are separate from the customer-facing uptime SLA described in KB-1005 — don't quote these numbers to customers as a contractual guarantee; they are internal operating targets only.

## Handoff Notes Standard

Every escalation must include a brief handoff note: what the customer is asking, what's already been tried, and why it's being escalated. Escalations without a handoff note are the single biggest driver of duplicate troubleshooting and slow Tier 2/3 response — this is the most common process complaint in our internal retros.

## De-escalation

Once Tier 2 or 3 resolves the underlying issue, the ticket is handed back to the original Tier 1 agent to communicate the resolution to the customer, preserving the customer relationship with their original point of contact.
