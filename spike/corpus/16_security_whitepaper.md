# Security Whitepaper — Encryption, Access Controls & Audit Logs

Doc ID: SEC-001 · Last updated: 25 Nov 2025 · Owner: Security Team

## Encryption

All data is encrypted in transit via TLS 1.2+ for every connection, including API, webhooks, and the agent dashboard. At rest, customer data is encrypted using AES-256, with encryption keys managed through our cloud provider's KMS and rotated annually.

## Network Architecture

Production infrastructure runs in isolated VPCs per region (EU/Frankfurt and US/Virginia — see KB-1004 for the data residency angle on this). Database access is restricted to application service accounts only; no engineer has standing direct production database access — temporary, logged, time-boxed access can be granted for incident response only.

## Access Controls

Internal employee access follows least-privilege: support engineers can view ticket metadata for debugging but cannot export bulk customer data without a second approver. Customer-facing role-based access control (Agent vs. Admin, plus Custom Roles on Enterprise — see KB-1007 and the v3.0 changelog) governs what a customer's own users can do inside their account.

## Audit Logs

As of v3.0 (Feb 2026), Enterprise accounts get a full exportable audit log of permission changes, billing changes, and logins, retained 12 months. Earlier plans have basic activity logging retained 30 days, primarily for our own debugging rather than customer export.

## Vulnerability Management

We run continuous automated dependency scanning and an annual third-party penetration test. The most recent pen test (Q4 2025) found two medium-severity issues, both remediated within the contractually-required 30-day window; no critical or high findings.

## Incident Response

Security incidents follow a documented response plan with customer notification commitments: confirmed data breaches affecting customer data are disclosed within 72 hours of confirmation, consistent with GDPR's breach notification expectations (see KB-1004 for the broader GDPR posture, which covers deletion requests specifically rather than breach response).

## Compliance Posture

We are SOC 2 Type II audited annually (report available under NDA via your CSM or sales contact) and GDPR-compliant for EU customer data. We are not currently HIPAA-compliant and do not recommend storing protected health information in ticket content.

## Employee Security Practices

All employees use hardware security keys (not SMS) for two-factor authentication on internal systems, and laptops are centrally managed with disk encryption enforced.
