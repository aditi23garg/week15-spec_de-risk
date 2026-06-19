# Release Notes v3 — Hotfixes & Patch Notes

Doc ID: REL-301 · Covers: v3.0.1 through v3.0.4 · Last updated: 04 Mar 2026

## Background

v3.0 (CHG-300) shipped 09 Feb 2026 with several Enterprise features (SSO, audit logs, custom roles, custom domains). As is typical for a release this size, a handful of issues surfaced in the first few weeks and were patched quickly. This document tracks those patch releases specifically — for the original feature list, see CHG-300.

## v3.0.1 — 12 Feb 2026 (3 days after launch)

- **Hotfix:** SAML SSO login failed for IdPs sending a multi-value email claim (some Azure AD configurations). Now takes the first value rather than erroring. This was the top-reported issue in the first 72 hours.
- Fixed: Audit log export occasionally omitted the final page of results for orgs with over 10,000 log entries.

## v3.0.2 — 19 Feb 2026

- **Hotfix:** Custom domain TLS certificate provisioning could silently stall if the CNAME record had a trailing dot — now handled correctly.
- Fixed: Custom Roles permission toggles for "Reporting" didn't correctly restrict access to the CSV export button, only the dashboard view.

## v3.0.3 — 25 Feb 2026

- Fixed: A rare issue where switching a user from a Custom Role back to the default Agent role left a stale permission cached for up to 10 minutes, occasionally granting access that should have been revoked. Flagged by our own security review, not a customer report — no evidence of exploitation.
- Minor: Audit log entries now include the acting user's IP address.

## v3.0.4 — 04 Mar 2026 (current)

- Fixed: Custom domain rollback (reverting to the default subdomain) could leave the old custom domain's DNS verification status stuck as "Pending" instead of clearing it, which was cosmetically confusing but not functionally harmful.
- Performance: SSO login latency improved roughly 200ms on average by caching IdP metadata instead of refetching it on every login attempt.

## What's Next

No further v3.0.x patches are currently planned; the next scheduled work is exploratory and not yet documented in a changelog. Agents should continue directing SSO, custom domain, and audit log questions to KB-1009, KB-1019, and this document's hotfix history respectively, rather than assuming an issue is "new" without checking here first.
