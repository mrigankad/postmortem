## Checkout incident

Summary

Checkout broke for a while on the 18th after a change. Somebody should have caught it.

## Impact

Many customers were affected for some time and support got a lot of calls.

## Timeline

- 2026-11-18T09:14Z Errors start on checkout.
- 2026-11-18 09:02 Config change deployed to all regions in one step.
- 10:01 PM IST Recovery confirmed by the team.
- Support was contacted by customers.
- 2026-11-18T09:31Z Alert opened, TBD who acted first.

## Root cause

The engineer was careless and forgot to check the pool size before the push.

Why 1: The pool was small.
Why 2: The value was wrong.

## What went badly

- The team failed to notice the alert for a while.
- Someone forgot to update the runbook.
- Human error caused the outage.

## Action items

- Be more careful with configuration changes.
  Owner: John
  Priority: high
  Due: next month
- Review the alert routing.
  Owner: team
  Priority: P1
  Due: TBD
- Add a canary check for profiles.
  Owner: Platform engineering lead
  Priority: P2
- Update the runbook.
  Owner: someone
  Priority: P3
  Due: 2026-12-20
