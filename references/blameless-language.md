# Blameless language

A postmortem describes how a system let an ordinary action cause harm. People acted on what they knew, with the tools and defaults they had. The language should show that.

## Replacement table

| Avoid | Write instead |
|---|---|
| should have | the check did not exist, or was not in the pipeline |
| failed to | did not, or the step was not automated |
| forgot to | the step was manual and not on the checklist |
| careless | the review did not cover this field |
| negligent | describe the control that was missing |
| human error | the process let one person make the change with no second check |
| the engineer pushed | the change was deployed by the pipeline after one approval |
| the team messed up | the rollout policy did not cover this change type |
| the on-call person was slow | the alert did not reach an on-call member until the first ticket |
| user error | the input was accepted without validation |

## Sentence patterns

Put the system in the subject.

- "The alert routed to a channel that no on-call member watches outside office hours."
- "The deploy pipeline applied the change to all regions in one step."
- "The check compared the pool size with the staging range, not the production range."
- "The runbook linked to a dashboard that was renamed in October."

Avoid patterns where a person is the subject of a failure verb:

- "Someone did not..."
- "The engineer missed..."
- "The lead should have..."

Rewrite each one as a condition. Ask what in the process made the step optional or invisible.

## Naming people

Do not name individuals in the narrative, the timeline, the root cause or the actions. Use the role that acted: "the on-call lead", "the deploy approver". If the role is unclear, say so and add an open question. Record names only in the incident tool, where the user already keeps them, and not in the postmortem.

## Quotes and logs

A quote from a chat or a log may contain blame words. Keep it only if the quote matters to the finding, and mark it as a quote. Do not let a quote carry the blame for a finding that the system can explain.

## Before publishing

Run these checks on the file:

1. Run the checker. Fix each blame WARN that is not inside a quote.
2. Search the file for "should have", "failed to", "forgot", "careless", "negligent", "human error", and any name you know.
3. Read each sentence in What went badly and ask: does the subject name a system part, a role, or a condition? If it names a person, rewrite it.
4. Read the root cause line alone. It should still make sense without the timeline, and it should not name anyone.
