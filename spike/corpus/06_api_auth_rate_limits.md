# API Authentication & Rate-Limiting Guide

Doc ID: KB-1006 · Last updated: 11 Feb 2026 · Audience: Developers / Support Agents fielding API questions

## Authenticating Requests

All Northwind Helpdesk API requests must include a bearer token in the `Authorization` header:

```
Authorization: Bearer nw_live_xxxxxxxxxxxxxxxxxxxx
```

API keys are generated under **Settings > Developer > API Keys** by an Admin or Owner (Agents cannot generate keys — see KB-1007). Keys are scoped to the organisation that created them and never expire automatically, though they can be revoked instantly from the same screen.

Note: prior to the v2.0 release, authentication used a query-string parameter (`?api_key=`). That method was removed as a breaking change — see KB-1013 for the full migration notes. Any integration still using the old query-string method will receive a 401 Unauthorized today.

## Rate Limits Per Tier

Rate limits are enforced per organisation, not per API key, and reset on a rolling 60-second window:

| Plan | Requests / Minute | Burst Allowance |
|---|---|---|
| Starter | API not available | — |
| Professional | 60 requests/min | +20 burst |
| Business | 300 requests/min | +100 burst |
| Enterprise | 1,000 requests/min (negotiable) | custom |

Exceeding the limit returns HTTP `429 Too Many Requests` with a `Retry-After` header indicating how many seconds to wait. We recommend exponential backoff rather than retrying immediately.

## Webhook Signing (related, but see KB-1011 for delivery failures)

Outbound webhooks are signed with an HMAC-SHA256 signature in the `X-Northwind-Signature` header so receivers can verify authenticity; this is separate from inbound API authentication.

## Common Agent Talking Points

If a customer says their integration "stopped working overnight," ask first whether they are still using the old `?api_key=` query parameter — this is the most common cause since the v2.0 migration. The second most common cause is hitting the rate limit on Professional during a bulk import; recommend upgrading to Business or batching requests.

## Versioning

The current API version is `v3`. Northwind supports the previous major version for 12 months after a new major version ships, after which it returns `410 Gone`.
