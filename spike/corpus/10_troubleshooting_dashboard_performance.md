# Troubleshooting: Slow Dashboard & Performance Issues

Doc ID: KB-1010 · Last updated: 05 Mar 2026

## Triage Questions to Ask First

Before escalating any "Northwind is slow" report, gather:
1. Which page specifically — the ticket list, an individual ticket, or the reporting dashboard? These have very different causes.
2. Is it slow for one agent or the whole org?
3. What browser and roughly how many browser extensions/tabs are open?

## Common Cause: Oversized Ticket Views

The single most common cause of a slow ticket list is a saved view with no filters on a high-volume account (5,000+ open tickets). Recommend adding a status or team filter to the view — this is a configuration fix, not a platform bug, in the large majority of cases.

## Common Cause: Reporting Dashboard on Large Date Ranges

The reporting dashboard (Business/Enterprise only) computes aggregates live for ranges under 90 days, but ranges beyond 90 days fall back to a slower nightly-precomputed table that can feel sluggish on first load (subsequent loads of the same range are cached for 1 hour). If a customer complains about a 1-year report view, this is expected behaviour, not a bug — though we are exploring a faster path for future releases.

## Common Cause: Browser Extensions

Ad blockers and some privacy extensions interfere with our real-time websocket connection (used for live ticket updates), causing the UI to silently fall back to polling every 30 seconds, which feels "slow" even though nothing is technically broken. Ask the customer to try an incognito window with extensions disabled as a quick diagnostic.

## When It IS a Platform Issue

Check status.northwindhelp.com first. If there's an active incident, performance complaints are very likely related, and agents should add a note to the ticket referencing the incident ID rather than troubleshooting individually. Genuine platform-side slowness (not the causes above) is rare and is usually visible on the status page within minutes because of our synthetic monitoring (see KB-1005 for how uptime/performance monitoring works).

## Escalation

If none of the above applies and the issue is reproducible, escalate to Platform Engineering with a HAR file (browser network export) attached — without it, the ticket will likely be sent back for more information, which slows everyone down.

## Related Docs

For webhook delivery problems (a backend, not frontend, performance topic), see KB-1011.
