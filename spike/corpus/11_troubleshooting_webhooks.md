# Troubleshooting: Webhook Failures & Retries

Doc ID: KB-1011 · Last updated: 22 Jan 2026

## What To Do When a Customer Reports Webhooks Aren't Being Delivered

Follow these steps in order:

1. **Check the Webhook Delivery Log.** Under Settings > Developer > Webhooks > [endpoint] > Delivery Log, every attempt is recorded with its HTTP status code and timestamp. This is the first place to look — most "webhooks aren't working" reports are explained immediately by what's in this log.
2. **Confirm the endpoint URL is reachable.** A non-2xx response (commonly a 404, 500, or timeout) from the customer's own server is the most frequent root cause. This is not a Northwind-side failure — it means their receiving endpoint is rejecting or erroring on our requests.
3. **Verify the signing secret.** If the customer's endpoint is validating the `X-Northwind-Signature` HMAC header (see KB-1006) and the secret on their side doesn't match the one shown in our dashboard, they will silently reject valid deliveries. Have them re-copy the secret from Settings > Developer > Webhooks.
4. **Check our retry status.** We retry failed deliveries automatically: at 1 minute, 5 minutes, 30 minutes, and 4 hours after the original failure (4 attempts total beyond the original). After the 4th retry fails, the event is marked **Dead** and will not be retried again automatically.
5. **Manually replay a dead event.** From the Delivery Log, an Admin can click **Replay** on any individual event (dead or not) to resend it on demand once the customer confirms their endpoint is fixed.
6. **If the endpoint looks healthy but deliveries still fail**, check whether the customer's firewall allowlists our outbound IP range (published at northwind.io/legal/ip-ranges) — some corporate firewalls block unrecognised IPs by default.

## When to Escalate

If the Delivery Log shows our system attempting delivery and getting connection timeouts/refused on a URL the customer insists is healthy, escalate to Platform Engineering with the endpoint URL and a sample event ID — there is a small chance of an egress issue on our side, though this is uncommon (fewer than 5 confirmed cases in the past year).

## A Frequent False Alarm

Customers sometimes report "webhooks stopped" right after rotating their signing secret without updating their verification code — always check step 3 before escalating further, it resolves the majority of reports.

For the broader API authentication and signature mechanism, see KB-1006.
