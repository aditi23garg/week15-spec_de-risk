# Troubleshooting: Login & SSO Issues

Doc ID: KB-1009 · Last updated: 18 Feb 2026

## Standard Login Failures

If a customer can't log in with email/password:

1. Confirm they're using the correct URL — each org has a unique subdomain (`{org}.northwindhelp.com`); a surprisingly common issue is customers trying to log in at the marketing site instead.
2. Check Settings > Team (as an Admin) to confirm the account isn't deactivated.
3. Have them use **Forgot Password** — reset emails expire after 1 hour, so if they say "the link didn't work," it likely expired; send a fresh one.
4. After 5 failed password attempts, the account locks for 15 minutes automatically. This is a security control, not a bug.

## SSO-Specific Issues

Enterprise customers can configure SAML-based SSO. Common SSO failure patterns:

- **"Redirect loop" after login** — usually means the SAML assertion's email claim doesn't exactly match the user's email in Northwind (case sensitivity matters). Ask the customer's IT admin to check the IdP claim mapping.
- **"No account found" error** — the user exists in the identity provider but hasn't been pre-provisioned in Northwind. Enterprise SSO does not auto-create users by default; an Admin must invite them first (see KB-1008), then SSO login will match by email.
- **Clock skew errors** — SAML assertions are time-bound; if the IdP server's clock is more than 5 minutes off from ours, assertions are rejected. This is rare but has happened with on-prem ADFS setups.

## Escalation Path

If steps above don't resolve it, gather: org subdomain, the exact error message or screenshot, timestamp (with timezone), and whether SSO or password login is affected. Escalate to the Platform Engineering on-call via the #escalations channel — do not escalate to Engineering without these four data points, it will be bounced back.

## What This Doc Does NOT Cover

This doc is about authentication failures only. If the customer IS logged in but pages load slowly or time out, that's a performance issue — see KB-1010. If the issue is webhooks not firing, see KB-1011.

## A Recurring Gotcha

Some customers configure SSO and forget to also disable password login, which is fine and supported — both can coexist. Don't assume enabling SSO requires disabling the password flow; that's a separate, optional toggle.
