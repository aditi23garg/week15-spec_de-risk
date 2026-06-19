# User Roles & Permissions Reference

Doc ID: KB-1007 · Last updated: 09 Mar 2026

## Role Types

Northwind Helpdesk has four role types, but the two most relevant for day to day support work are **Agent** and **Admin**. (Team Lead and Owner exist too — Owner is a single special Admin who cannot be removed, and Team Lead is an Agent with limited extra visibility into one team's queue. This doc focuses on the Agent vs. Admin distinction since that's the most common agent question.)

## Agent Permissions

An Agent can:
- View and respond to tickets assigned to them or unassigned in their team's queue
- Use canned responses and the knowledge base
- Tag, snooze, and close tickets
- See their own performance stats on the reporting dashboard (read-only, own data only)

An Agent **cannot**:
- Access Settings > Billing (cannot view invoices, change plans, or update payment methods)
- Generate or revoke API keys
- Add, remove, or change the role of other users
- Configure automation rules or webhook endpoints
- Edit knowledge base categories or publish/unpublish articles (Agents can draft but not publish)
- View org-wide reporting across all agents/teams

## Admin Permissions

An Admin has every Agent permission, plus full access to:
- Settings > Billing (view invoices, change plans, update payment method)
- Settings > Developer (API keys, webhook endpoints)
- User management (invite, remove, change roles for any user)
- Automation rules and routing configuration
- Org-wide reporting dashboard across all teams and agents
- Knowledge base publishing controls

## Why This Matters for Support

When a customer Agent reports "the Change Plan button is missing" or "I can't add a teammate," the answer is almost always: they are logged in as an Agent, not an Admin, and that's by design, not a bug. Direct them to ask an Admin/Owner on their account to perform the action, or to be promoted if they should have Admin rights.

## Changing a User's Role

Only an existing Admin or Owner can promote or demote another user, from **Settings > Team > [user] > Edit Role**. There is no self-service way for an Agent to grant themselves Admin rights, which is intentional from a security standpoint.

For the onboarding steps to add a brand new agent in the first place, see KB-1008.
