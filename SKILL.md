---
name: postmortem
description: |
  Turns an incident timeline and notes into a blameless postmortem: summary, impact with numbers, UTC timeline, root cause with five whys, what went well and badly, and action items with an owner role, priority and due date.
  Rewrites blame into system terms, such as "the alert was routed to a channel nobody watched".
  Use when someone says "postmortem", "post-incident review", "incident review", "root cause analysis", or pastes an outage timeline and asks what happened.
metadata:
  version: "1.0.0"
---

# Postmortem

## Why it exists
An incident review is useful only when it changes the system. Most postmortems fail in one of three ways. They name a person as the cause, so people stop reporting near misses. They stop at the trigger and never ask why the system let one action do so much harm. Or their action items have no owner, no priority and no date, so nothing ships. A review that counts the impact, fixes the timeline in UTC, asks five whys about system conditions, and gives every action an owner role and a date is short to write and quick to check.

Two things make it blameless rather than soft:
- **System causes.** The root cause is a condition in the process, tooling or design that let a normal action produce harm. People acted on what they knew at the time.
- **Owned actions.** Each action has a role that will do the work, a priority that says how soon, and a date that can be checked.

## Working rules
- The postmortem is for the people who run the system. It is not a verdict and not a legal record.
- Write in plain words. No em or en dashes. Write every time in UTC.
- Never name an individual as the cause or as an action owner. Use roles.
- Mark what is known and what is inferred. An inference without evidence is an open question.
- Keep the section order fixed so the checker and the reader find things in the same place.
- Never invent numbers. If the impact is unknown, write "unknown" and add an action to measure it.
- Use the incident's own words for systems and customers. Do not rename a service to make it sound better.
- Keep drafts out of the shared record until the checker has no FAIL. A half-written review read as final does harm.
- Write the summary last. It is easier to state the outcome once the timeline and the impact are fixed.
- Quote people only when the quote is about the system, such as a log line or a tool message. Do not quote a person's apology or self-criticism.

## How to work
1. **Collect the inputs.** Ask for the alert history, deploy log, chat or call notes, and customer tickets. Get the incident start and end in UTC and the severity. Ask at most three questions before drafting.
2. **Write the timeline first.** One entry per event, each with an ISO-8601 UTC stamp. Read `references/timeline-and-5-whys.md`. Fix the sequence before any analysis.
3. **Write the impact.** Users affected, duration, failed requests or orders, support tickets, and money where known. Give each number a source.
4. **Write the summary.** Three or four sentences: what broke, for how long, how many were affected, and how it ended. Say whether the fix is temporary.
5. **Find the root cause.** Ask five whys about system conditions. Stop when the answer is a gap you can change. Read the same reference for the method.
6. **List what went well and what went badly.** Describe system behaviour. Use `references/blameless-language.md` to rewrite any sentence that makes a person the subject of a failure.
7. **Write the action items.** Three to eight items. Each has an owner role, a priority (P0 to P3) and a due date (YYYY-MM-DD). Read `references/action-items-guide.md`.
8. **Check and fix.** Save the file as `postmortem.md` and run `python -I scripts/check_postmortem.py postmortem.md`. Fix every FAIL. Decide each WARN and write one sentence on why you kept it. Run again until there are no FAILs and the score is at least 90.
9. **Hand it over.** Return the file path and the checker score. Leave publishing and sharing to the user.
10. **Offer a second pass when facts arrive late.** If the user adds a log or a ticket after the draft, add the new events to the timeline first, then re-run the five whys. Do not patch the summary alone.

If the user asks for a document format, such as Word or a slide deck, keep the section order and the UTC stamps. The checker reads markdown only, so run it on the markdown source before converting.

## Output spec
- `postmortem.md` with these sections, in this order: title (an H1), `## Summary`, `## Impact`, `## Timeline (UTC)`, `## Root cause`, `## What went well`, `## What went badly`, `## Action items`.
- Timeline as a table or bullets. Each entry starts with a stamp such as `2026-12-01T10:32Z`, in ascending order.
- Root cause with lines `Why 1:` to `Why 5:`, then one line that states the root cause in system terms.
- Action items as a table with Action, Owner, Priority and Due date columns, or as bullets with `Owner:`, `Priority:` and `Due:` lines.
- Priority scale, used by the checker: P0 customer impact now, fix within a week; P1 fix this sprint; P2 fix this quarter; P3 worth doing, no date pressure.
- Checker output with the score and each WARN kept, with one sentence on why.
- Length: most reviews fit on two to four pages. Put detail in the timeline table, not in the prose.

The checker is strict on the parts a reader scans for: section names, UTC stamps, the five whys, and the three fields on each action. It is lenient on prose style, so the reading check in rules 16 and 17 is still needed.

## 1. Start from the timeline, not the conclusion
Before: "The root cause was a bad config, so the fix is to review configs."
After: Write the timeline with every event and its stamp. Then read the findings off it, so each finding points at a row.

## 2. Every time carries a UTC stamp
Before: "The alert fired around 9 in the morning IST."
After: "2026-11-18T03:44Z: the checkout error alert fired." Convert local times before writing them, and keep the source time in the source column if you need it.

## 3. Impact is counted, not described
Before: "Many customers were affected for a while."
After: "About 9,400 of 156,000 checkout attempts failed over 47 minutes (6.0%)."

## 4. The summary states four facts
Say what broke, how long it lasted, who was affected, and how it ended. A reader who stops after the summary should know the outcome and whether it is over.

## 5. Name the system, not the person
Before: "An engineer pushed a bad value to production."
After: "The value reached production because the profile merge copied a staging setting, and no check compared the profile with its environment."

## 6. Keep the trigger and the root cause apart
The trigger is the event that started the incident. The root cause is the condition that let the trigger do harm. A postmortem that lists only the trigger has not finished the analysis.
Before: "Root cause: a bad value was deployed."
After: "Trigger: a staging value was deployed. Root cause: profile merges copy values across environments, and configuration skips the canary check."

## 7. Five whys end at a condition you can change
Each "because" is a missing check, a default, a gap in policy, or an unclear signal. A person's action belongs in the trigger, not in the answer to why.
Before: "Why 5: because people are careless."
After: "Why 5: configuration changes were left out of the rollout policy when it was written."

## 8. What went well is specific and real
Name the behaviour and what it saved. A vague compliment teaches nothing and reads as filler.
Before: "The team did a great job responding."
After: "The rollback script ran in four minutes from the decision to the first region."

## 9. What went badly is written as conditions
Describe the gap in the system. Do not describe the speed or attention of a responder.
Before: "The responder was slow to notice the alert."
After: "The alert posted to a channel that no on-call member watches outside office hours."

## 10. Every action traces to a finding
Each action links to a why, a timeline gap, or a what-went-badly line. An action with no finding behind it is a wish, so drop it or tie it to a finding.

## 11. Each action has an owner role
The owner is a role such as deploy pipeline owner, on-call lead or platform engineering lead. Do not write "team", "someone", or a personal name. Roles outlast people.
Before: "Owner: team."
After: "Owner: on-call lead."

## 12. Each action has a priority from P0 to P3
Use the scale in the output spec. Write the number and, if it helps, the window in brackets.
Before: "Priority: high."
After: "Priority: P1 (fix this sprint)."

## 13. Each action has a due date in YYYY-MM-DD
Give a calendar date that is after the incident. Relative phrases such as "next month" cannot be checked, so the checker warns on them.
Before: "Due: next month."
After: "Due: 2026-12-18."

## 14. Actions change the system
An action that asks people to try harder will not hold. Change a default, add a check, add a route, or add a test. If the only option is training, say why the system cannot be changed yet.
Before: "Action: be more careful with configuration changes."
After: "Action: stage configuration changes through the same canary rollout as code."

## 15. Unknowns are stated, not guessed
Write what you could not confirm and what would confirm it. Turn each unknown into an action with an owner role.
Before: "The alert was probably muted by someone."
After: "Unknown: whether the alert was muted. Action: record alert mute history (owner: observability lead, due 2026-12-31)."

## 16. Blame words are rewritten before the file ships
The checker flags "should have", "careless", "failed to", "forgot to", "negligent" and "human error". Some are fine in a quote, but most mean a system gap is hidden. Rewrite as a condition.
Before: "The team failed to check the pool size."
After: "The pool size was not part of the pre-deploy check."

## 17. Do not gold-plate the review
Three to eight actions is the range. A list of twenty actions is a list nobody closes. Keep the actions that close a finding and move the rest to a backlog note.
Before: twenty actions, each with a vague owner.
After: five actions, each linked to a why, each with a role, priority and date.

## When not to act
- The incident is still open. Write a status update and say the postmortem will follow when the incident closes.
- The user wants to decide blame for an employment or legal matter. A blameless postmortem does not decide that. Say so and point to the right process.
- The input is a single alert with no impact. Ask for the impact, or write a short note instead of a full review.
- The user only wants their existing file checked. Run the checker and report the findings. Do not rewrite the file.

## What to return
- The postmortem in the section order above, or the path to `postmortem.md`.
- The checker score, for example "Score: 93/100", and each WARN kept with one sentence on why.
- The number of action items and the earliest due date.
- One line naming the unknown that would change the impact numbers most.

## References
- `references/timeline-and-5-whys.md`: how to build a UTC timeline from logs, convert local times, and run a five whys that ends at a system condition, with a worked chain.
- `references/action-items-guide.md`: owner roles, the P0 to P3 scale with windows, kinds of action, and good and weak examples with the table format the checker reads.
- `references/blameless-language.md`: a replacement table for blame words, sentence patterns that put the system in the subject, and a final search to run before publishing.
- `scripts/check_postmortem.py`: dependency-free checker for a markdown postmortem. Run `python -I scripts/check_postmortem.py postmortem.md`. Samples are in `scripts/examples/`.
