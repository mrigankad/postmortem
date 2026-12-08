# Postmortem: checkout errors after a configuration change

Incident INC-2026-114. Severity SEV-2. Status: final. Review date 2026-11-25.

## Summary

On 2026-11-18, the checkout API returned errors to about 6% of requests for 47 minutes. A configuration change lowered the database connection pool size and reached all regions in one step. Service recovered when the change was rolled back. No payment was captured twice. Customers who saw an error could retry, and most did.

## Impact

- Users affected: about 9,400 checkout attempts failed out of 156,000 attempts in the window (6.0%).
- Duration: 47 minutes, from 2026-11-18T09:14Z to 2026-11-18T10:01Z.
- Orders not completed: 1,180 (source: order service log, reconciled on 2026-11-19).
- Support tickets: 212 in the 24 hours after the incident.

## Timeline (UTC)

| Time (UTC) | Event |
|---|---|
| 2026-11-18T09:02Z | Configuration change deployed to all regions in one step. |
| 2026-11-18T09:14Z | Checkout error rate passes 2%. The alert posts to the shared alert channel. |
| 2026-11-18T09:31Z | First human response: an on-call engineer opens the alert after a customer ticket reaches the support queue. |
| 2026-11-18T09:38Z | Incident declared. Rollback decision taken by the on-call lead. |
| 2026-11-18T09:49Z | Rollback applied in the first region. The other regions follow in four minutes. |
| 2026-11-18T10:01Z | Error rate back under 0.1%. Incident closed at 10:20Z after a 20-minute watch. |

## Root cause

Configuration changes skip the staged canary rollout that code changes use. The profile merge also copied a staging pool size into production, and no check compared the value with the target environment.

- Why 1: Checkout returned errors because the connection pool was exhausted at 2026-11-18T09:14Z.
- Why 2: The pool size fell from 200 to 40 because the staging value was active in production.
- Why 3: The production profile inherited the staging value, since profile merges are applied by default and the template does not mark the field as environment-specific.
- Why 4: The change reached all regions at once because the deploy pipeline has no staged rollout for configuration files.
- Why 5: Configuration changes were left out of the rollout policy when it was written, so they were treated as low risk.

## What went well

- The alert fired 12 minutes after the first errors and linked the dashboard that shows pool usage.
- The rollback script ran in about four minutes from the decision to the first region.
- The status page was updated within 15 minutes of the incident declaration.

## What went badly

- The alert posted to a channel that no on-call member watches outside office hours. The first human response came from a customer ticket.
- The runbook for pool exhaustion linked to a dashboard that was renamed in October and was not updated.
- Configuration files were not covered by the canary check, so a value that is wrong for one environment could reach every region.

## Action items

| Action | Owner | Priority | Due date |
|---|---|---|---|
| Stage configuration changes through the same canary rollout as code | Deploy pipeline owner | P1 | 2026-12-18 |
| Reject profile values that differ from the target environment's allowed range | Platform engineering lead | P1 | 2026-12-18 |
| Route checkout error alerts to the on-call pager, with the shared channel as a copy | On-call lead | P0 | 2026-11-27 |
| Fix the runbook link and add a check that runbook links resolve | Documentation owner | P2 | 2026-12-11 |
| Record alert mute history so the next review can show whether an alert was silenced | Observability lead | P3 | 2026-12-31 |
