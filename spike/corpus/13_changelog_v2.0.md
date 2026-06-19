# Changelog v2.0 — New Features & Breaking Changes

Doc ID: CHG-200 · Released: 14 Sep 2025

## Headline Features

- Automation Rules engine (trigger + condition + action) — available on Professional and above.
- Reporting Dashboard v1 — handle time, CSAT, and volume-by-tag charts.
- Webhooks (outbound) — subscribe to ticket.created, ticket.updated, ticket.closed events.

## Breaking Changes — Read Before Upgrading

v2.0 introduced three breaking changes to the public API. Integrations built against v1 **will break** unless updated:

1. **Authentication method changed.** The old `?api_key=` query-string parameter is **removed**. All requests must now use an `Authorization: Bearer <token>` header. Requests still using the query parameter return `401 Unauthorized`. (Full guide: KB-1006.)
2. **Webhook payload format changed from XML to JSON.** Any existing webhook receiver parsing XML will fail to parse the new JSON body. The `Content-Type` header now correctly reports `application/json`.
3. **The legacy `/v1/tickets` endpoint is deprecated** in favour of `/v3/tickets` with a restructured response shape (nested `customer` object instead of flat `customer_email`/`customer_name` fields). `/v1/tickets` will return `410 Gone` 12 months after this release per our standard deprecation window.

## Minor Changes

- New `priority` field on tickets (low/normal/high/urgent), defaults to normal.
- Knowledge base articles now support markdown tables.
- Agent avatars added to the ticket list view.

## Known Issues at Release

- Automation rules using the "time since last reply" condition could fire up to 2 minutes late under high load. Fixed in v2.5.
- The Professional plan's billing invoice briefly mislabeled itself "Proffesional" due to a template typo — cosmetic only, fixed in v2.5.

## Migration Guidance for Agents

If a customer reports their integration broke "after an update," ask which authentication method and payload format they were using before assuming it's unrelated to this release — this is consistently the top cause of "it suddenly stopped working" tickets for technical customers in the months after a major version ships.

## Looking Ahead

v2.5 (bug-fix focused) followed in Nov 2025, and v3.0 (enterprise features) shipped in Feb 2026 — see those changelogs for what came after.
