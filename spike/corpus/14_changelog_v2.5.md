# Changelog v2.5 — Bug Fixes & Minor Improvements

Doc ID: CHG-250 · Released: 18 Nov 2025

## Summary

v2.5 was a stabilisation release following v2.0's larger API changes (see CHG-200 for the breaking changes if you haven't migrated yet). No breaking changes shipped in this release.

## Fixes

- Fixed automation rules' "time since last reply" condition firing up to 2 minutes late under high load (root cause: a queue worker pool that was undersized for Business-tier ticket volume).
- Fixed the invoice template typo that displayed "Proffesional" instead of "Professional" on certain historical invoices.
- Fixed a bug where removing an agent from a team did not immediately stop new ticket assignment — there was up to a 60-second window where a ticket could still route to a just-removed agent.
- Fixed knowledge base search returning stale results for up to 10 minutes after publishing an edit.
- Fixed a rare race condition where two agents replying within the same second to the same ticket could both succeed despite collision detection (extremely low frequency, but high customer-visible impact when it happened).

## Minor Improvements

- Canned responses can now include merge fields for customer first name and ticket ID.
- The ticket list now supports a "Snoozed until" column.
- Webhook delivery logs (KB-1011) now retain 30 days of history instead of 7.
- Added a CSV export option to the reporting dashboard.
- Slack `/northwind reply` command (KB-1012) now confirms successful send with a checkmark reaction instead of a separate message, reducing channel noise.

## Performance

- P95 ticket-list load time improved roughly 30% for accounts with over 10,000 tickets, due to a new database index on ticket status + team.

## Deprecation Notices

None in this release. The `/v1/tickets` deprecation clock from v2.0 continues unaffected — see CHG-200 for the 12-month removal date.

## Upgrade Notes

This release required no customer action. All changes were deployed server-side with no client-side migration steps, unlike v2.0.
