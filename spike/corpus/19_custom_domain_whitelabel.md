# Custom Domain & White-Label Setup Guide

Doc ID: KB-1019 · Last updated: 19 Feb 2026 · Plan: Enterprise only (introduced in v3.0)

## What This Feature Does

Enterprise customers can serve both the agent-facing dashboard and the customer-facing help centre from their own domain (e.g., `support.acmecorp.com`) instead of the default `acmecorp.northwindhelp.com` subdomain. This is purely cosmetic/branding — functionality is identical either way.

## Setup Steps

1. In **Settings > Enterprise > Custom Domain**, enter the desired subdomain (e.g., `support.acmecorp.com`).
2. Northwind generates a CNAME target (e.g., `custom.northwindhelp.com`) — the customer's IT team adds a CNAME record pointing their subdomain to this target in their own DNS provider.
3. Once DNS propagates (can take a few minutes to 48 hours depending on the customer's DNS provider and TTL settings), Northwind automatically provisions a TLS certificate for the new domain via our certificate authority integration — no manual certificate upload is needed.
4. Northwind verifies the CNAME and certificate, then flips the custom domain live. The old `*.northwindhelp.com` subdomain continues to work and redirects to the custom domain going forward.

## White-Label Branding Options

Beyond the domain itself, Enterprise accounts can also:
- Replace the Northwind logo with their own in the agent dashboard header and the customer help centre.
- Set a custom colour theme (primary/accent colours) applied across both surfaces.
- Remove the "Powered by Northwind" footer from the customer-facing help centre (this footer remains on the agent dashboard regardless of plan, since that's an internal tool, not customer-facing).

## Common Setup Issues

The most frequent issue is a CNAME record pointed at the wrong target, or a conflicting A record left in place from a previous tool — both prevent our verification step from passing. The second most common issue is an overly aggressive corporate DNS TTL (24+ hours) that simply requires waiting it out; there's no way to force-propagate DNS from our side.

## Rollback

A customer can revert to the default `*.northwindhelp.com` subdomain at any time from the same settings screen; this takes effect within minutes since it doesn't depend on external DNS.

## Related

For the broader list of what's new in v3.0 beyond this feature, see CHG-300.
