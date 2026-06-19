# Billing Plans, Pricing Tiers & Invoice FAQ

Doc ID: KB-1002 | Last updated: 28 Feb 2026 | Owner: Billing Ops

## Monthly Pricing

Northwind Helpdesk is sold on four plans, billed monthly or annually (annual saves ~15%):

| Plan | Monthly Price | Seats Included | Notes |
|---|---|---|---|
| Starter | $29/month | up to 3 agents | Email + chat channels only |
| Professional | $79/month | up to 10 agents | Adds API access, automation rules |
| Business | $199/month | up to 25 agents | Adds reporting, integrations, custom roles |
| Enterprise | Custom pricing | unlimited | Contact sales — includes SSO, dedicated CSM |

All prices are per organisation, not per seat, up to the included seat count. Additional seats beyond the included count are $8/agent/month on Starter and Professional, $6/agent/month on Business.

## What's Included at Each Tier

Starter is intended for small teams testing the product; it excludes the REST API and automation rules entirely. Professional unlocks the API (see KB-1006 for rate limits) and basic automation. Business adds the full reporting suite and the Slack/Salesforce/Zendesk integrations (KB-1012). Enterprise adds SSO/SAML, audit logs, and a named customer success manager.

## Invoice FAQ

**Q: When am I billed?** Monthly plans are billed on the signup anniversary date. Annual plans are billed once per year on the renewal date.

**Q: Can I get a PDF invoice?** Yes — every invoice is available as a PDF under Settings > Billing > Invoice History within 24 hours of the charge.

**Q: Why does my invoice show a prorated line item?** Mid-cycle plan changes (see KB-1003 for upgrade/downgrade mechanics) generate a prorated credit or charge calculated to the day.

**Q: Do you charge sales tax / VAT?** Tax is calculated based on the billing address on file and appears as a separate invoice line where applicable.

**Q: What payment methods are accepted?** Visa, Mastercard, Amex, and (Business/Enterprise only) ACH or wire transfer.

## A Note on Typos in Old Invoices

A handful of invoices generated before Nov 2025 mislabel the Professional plan as "Proffesional" due to a template bug — this was cosmetic only and didn't affect the charged amount. It was fixed in the v2.5 release.

For upgrade and downgrade steps, see KB-1003. For SLA credits, see KB-1005. Do not quote rate limits from this document — see KB-1006.
