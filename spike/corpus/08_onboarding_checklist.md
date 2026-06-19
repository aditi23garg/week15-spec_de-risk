# Onboarding Checklist for New Support Agents

Doc ID: KB-1008 · Last updated: 30 Jan 2026 · Owner: Customer Success

## Purpose

This checklist walks an Admin through adding a brand new agent to a Northwind Helpdesk account, from invite to first ticket.

## Step by Step: Setting Up a New Agent

1. **Send the invite.** An Admin goes to **Settings > Team > Invite Agent**, enters the new hire's work email, and selects the **Agent** role (see KB-1007 for what that role can and cannot do).
2. **New agent accepts.** The invitee receives an email, clicks the link, and sets a password (or signs in via SSO if the org has Enterprise SSO configured).
3. **Assign to a team.** The Admin assigns the new agent to at least one team/queue under **Settings > Teams** so tickets start routing to them.
4. **Configure notification preferences.** The new agent should set their own notification settings (email vs. in-app vs. Slack, if Slack integration is enabled — see KB-1012) under **My Settings > Notifications**.
5. **Complete the training module.** Every new agent must complete the in-product "Northwind Basics" training module (about 25 minutes) before tickets are auto-assigned to them. This is enforced by the system, not optional.
6. **Shadow a senior agent.** We recommend (not enforced by the system) that the new agent shadow a senior agent for their first 5–10 tickets, replying as an internal note first before sending externally.
7. **First solo ticket.** Once shadowing is complete, the Admin or Team Lead removes the shadowing flag and the agent begins handling tickets independently.

## Typical Timeline

Steps 1–4 take under 15 minutes. Step 5 (training module) takes about 25 minutes. Step 6 (shadowing) is the variable part and is the main driver of the ~6-week ramp time leadership has flagged as too slow — most of that time is informal knowledge transfer about product details that isn't written down anywhere centrally, which is exactly the gap a support copilot is meant to close.

## Common Setup Mistakes

The most common mistake is forgetting step 3 (team assignment) — without it, the new agent can log in but will never receive tickets and will assume something is broken. The second most common mistake is assigning Admin instead of Agent role by default "to be safe," which violates least-privilege and is flagged in security reviews.

## Offboarding

For removing an agent who is leaving, see the separate Offboarding doc (not covered here) — do not simply deactivate via the same screen without following the data-handoff steps in that doc.
