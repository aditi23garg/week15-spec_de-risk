# Changelog v3.0 — Enterprise Features

Doc ID: CHG-300 · Released: 09 Feb 2026

## Headline Features

v3.0 is our biggest release since launch, focused entirely on Enterprise-tier needs:

- **SAML-based SSO** — Enterprise orgs can now connect an identity provider (Okta, Azure AD, on-prem ADFS tested) for single sign-on. See KB-1009 for common SSO troubleshooting.
- **Audit Logs** — every permission change, billing change, and login is now recorded in an exportable audit log, retained for 12 months.
- **Custom Roles** — Business and Enterprise can now define roles beyond the default Agent/Admin split, with granular permission toggles (this supplements, not replaces, KB-1007's Agent/Admin reference, which still covers the two default roles most accounts use).
- **Custom Domain / White-Label** — Enterprise customers can serve the agent dashboard and customer-facing help centre from their own domain instead of the northwindhelp.com subdomain. Full setup steps are in KB-1019.
- **Dedicated CSM Program** — formalises what was previously an ad hoc benefit; every Enterprise account is now assigned a named Customer Success Manager at signup.

## API Changes

The public API moves to `v3` as the default version (matching this release number, which is coincidental — API versioning and product versioning are tracked separately and won't always line up like this again). `v2`-equivalent behaviour remains available at `/v2/` for 12 months.

## Minor Changes

- New `custom_fields` object on tickets, configurable per-organisation (Business/Enterprise).
- Reporting dashboard now supports saved report templates.
- Knowledge base supports per-article access control (public vs. logged-in-customers-only).

## Known Issues at Release (see hotfix notes)

A handful of issues shipped with v3.0 and were patched quickly after release — see the dedicated v3 release/hotfix notes document for the patch-level detail rather than duplicating it here.

## Pricing Impact

No existing customer's price changed as a result of v3.0. New Enterprise contracts signed after this release include the features above as standard; existing Enterprise contracts received them at no additional cost at their next renewal.
