# SLA Guarantees & Uptime Commitments

Doc ID: KB-1005 · Last updated: 20 Dec 2025

## Uptime Guarantee

Northwind Helpdesk commits to a **99.9% monthly uptime guarantee** across the Business and Enterprise plans (the SLA does not formally apply to Starter or Professional, though we operate the same infrastructure for all tiers in practice).

"Uptime" is defined as the core product being reachable and able to receive, store, and display tickets. Scheduled maintenance windows (announced at least 72 hours in advance) are excluded from the uptime calculation.

## Service Credits for Downtime

If actual monthly uptime falls below the guarantee, affected Business/Enterprise customers are eligible for a service credit applied to their next invoice:

| Monthly Uptime | Service Credit |
|---|---|
| 99.0% – 99.89% | 10% of that month's invoice |
| 95.0% – 98.99% | 25% of that month's invoice |
| Below 95.0% | 100% of that month's invoice |

Credits are not paid as cash refunds — they are applied as a credit balance against future invoices. Customers must request the credit within 30 days of the incident by emailing **support@northwind.io** with their account ID; credits are not issued automatically.

## How Uptime Is Measured

We use third-party external monitoring (synthetic checks every 60 seconds against the public API and the agent dashboard) — not internal-only metrics — specifically so customers can audit the numbers independently. The monthly uptime report is published on status.northwind.io on the 3rd business day of the following month.

## What Counts as an Incident

A degraded-but-functioning state (e.g., elevated latency that doesn't prevent ticket access) is logged as a "performance incident" but does not count against the uptime guarantee unless it crosses a full outage threshold for at least 5 consecutive minutes.

## Historical Note

In Q3 2025 we had a single incident (a regional database failover that took 40 minutes) that triggered the 10% credit tier for all Business/Enterprise customers in the affected region; this is documented in our public post-mortem.

For questions about webhook delivery failures specifically (a different topic from platform uptime), see KB-1011.
