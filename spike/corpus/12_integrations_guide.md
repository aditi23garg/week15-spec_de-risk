# Integrations Guide — Slack, Salesforce, Zendesk

Doc ID: KB-1012 · Last updated: 14 Feb 2026 · Plans: Business and Enterprise only

## Overview

Three first-party integrations ship today: Slack, Salesforce, and a Zendesk **import** tool (one-way migration, not a live sync). All three are configured under Settings > Integrations and are gated to Business and Enterprise plans.

## Slack Integration

Connect a Slack workspace to receive a notification in a chosen channel whenever a new ticket is created, or whenever a ticket breaches its SLA timer. Agents can also reply to a ticket directly from Slack using the `/northwind reply` command, which posts the reply back to the customer through the normal channel (email or chat widget) the ticket originated from. Setup takes under 5 minutes via OAuth — no API key needed for this one.

## Salesforce Integration

The Salesforce integration syncs ticket and contact data bidirectionally: a new Northwind ticket can auto-create or attach to an existing Salesforce Case, and key fields (status, priority, last-reply timestamp) sync back every 15 minutes. This requires a Salesforce admin to install our managed package from the AppExchange and authorise it with an OAuth connected app — this step cannot be completed by a Northwind Agent or Admin alone; it needs Salesforce-side admin access too.

## Zendesk Import

Unlike the other two, this is a **one-time import**, not an ongoing integration. It pulls historical tickets, macros (mapped to our canned responses), and knowledge base articles from a connected Zendesk account into Northwind. Run it once during migration; running it twice will create duplicate tickets, so we strongly discourage re-running an import that already completed. Imports of more than 50,000 tickets should be scheduled with our migrations team rather than self-served, since they can take several hours and we'd like to monitor them.

## Common Setup Problems

The most frequent Slack issue is the integration silently stopping after someone uninstalls or reinstalls the Northwind app in their Slack workspace settings — this requires reconnecting from our side too, it doesn't auto-heal. The most frequent Salesforce issue is an expired OAuth token after a Salesforce password policy change; reauthorising fixes it.

## Where This Fits With the API

These are pre-built integrations, distinct from the general-purpose REST API and webhooks covered in KB-1006 — customers wanting a custom integration with a tool not listed here should be pointed to the API docs instead.
