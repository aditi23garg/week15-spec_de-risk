# Data Privacy & GDPR Compliance Policy

Doc ID: KB-1004 · Last updated: 02 Apr 2026 · Owner: Legal & Compliance

## Scope

This document covers how Northwind Helpdesk handles personal data under GDPR, and specifically the process for honouring a data subject's deletion request ("right to erasure").

## What Personal Data We Process

Ticket content, customer email addresses, names, and any attachments uploaded to a ticket are treated as personal data. Northwind acts as a data **processor** on behalf of our customers (who are the data **controllers** for their own end-users).

## Handling a GDPR Data Deletion Request

When a data subject (an end-user of one of our customers, or a customer's own staff member) requests deletion:

1. The request must come in writing, either to **privacy@northwind.io** or via the in-app **Privacy Request** form under Settings > Privacy.
2. Our Privacy team verifies the requester's identity within **3 business days**.
3. Once verified, all associated tickets, chat transcripts, and attachments tied to that individual are queued for permanent deletion.
4. The individual's personal data is fully purged from production systems within **30 days** of verification.
5. Because of how backups are retained for disaster recovery, the same data is purged from encrypted backup snapshots within **90 days** — backups are not searchable or restorable selectively, so this is the maximum time a residual copy could theoretically exist.
6. A confirmation email is sent to the requester once production deletion (step 4) is complete; backups purge silently afterward.

## What Is NOT Deleted

Aggregated, anonymised analytics (e.g., "ticket volume by month") that no longer reference an identifiable individual are retained indefinitely, since anonymised data falls outside GDPR's definition of personal data.

## Data Residency

Customer data is stored in either the EU (Frankfurt) or US (Virginia) region, selected at signup. Cross-region transfer requires a written request and is handled by the Compliance team, not by support agents.

## Sub-processors

Northwind uses a small number of sub-processors (cloud hosting, email delivery, and error monitoring). The current list is published at northwind.io/legal/subprocessors and is reviewed quarterly.

## What Agents Should NOT Do

Agents should never manually delete ticket data from the database or admin tools in response to a GDPR request — all deletions must go through the verified Privacy Request workflow above so there is an audit trail. Escalate any deletion request you receive directly in a support ticket to the Privacy team immediately rather than actioning it yourself.
