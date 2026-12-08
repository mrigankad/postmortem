# Timeline and five whys

## Build the timeline first

Collect every source before writing a line: alert history, deploy and change logs, chat or call notes, customer tickets, and the status page history. Sort all events by time, then cut anything that is not an event (opinions, guesses, restatements).

### Stamp format

Use ISO-8601 UTC with a Z suffix. Add seconds when the source has them.

| Good | Why |
|---|---|
| `2026-12-01T10:32Z` | Date, T, 24-hour time, Z. The checker parses this form. |
| `2026-12-01T10:32:15Z` | Same, with seconds from the source log. |
| `2026-12-01 10:32` | No Z and no T. The checker flags it. |
| `10:32 PM IST` | Local time with no date. The checker flags it. |

### Converting local times

Subtract the offset to get UTC.

- India Standard Time is UTC+5:30. 15:02 IST is 09:32Z.
- Pacific Standard Time is UTC-8. 02:32 PST is 10:32Z.
- Central European Time in winter is UTC+1. 11:00 CET is 10:00Z.

Check the date too. 00:30 IST on the 2nd is 19:00Z on the 1st.

### Events to include

Include these where they happened, even if the answer is "not known":

1. The trigger (the change, the load, the failure that started it).
2. The first symptom in the system.
3. The first alert, and the channel or pager it reached.
4. The first human response.
5. The declaration of the incident.
6. Each mitigation attempt, including failed ones.
7. The recovery point, when the user-facing error stopped.
8. The close, when the incident was marked resolved.

The gap between steps 2 and 4 is the detection gap. Write it as a number in the impact or the summary, and give it its own finding.

### Table layout the checker reads

```markdown
| Time (UTC) | Event |
|---|---|
| 2026-12-01T10:32Z | Config change deployed to all regions in one step. |
| 2026-12-01T10:41Z | Error rate passes 2%. Alert posts to the shared channel. |
```

Bullets also work, with the stamp first:

```markdown
- 2026-12-01T10:32Z Config change deployed to all regions in one step.
```

Keep the order strictly ascending. If two events share a minute, write the seconds.

## Five whys

Start from the impact, not from the trigger. Ask why it happened, answer with one sentence, then ask why that was true. Repeat until the answer is a condition you can change.

### What counts as an answer

A good answer names a condition:

- a missing check
- a default that is unsafe
- a rule that does not cover a case
- a signal that was not wired to a person
- a process that allowed one step with no second look

A weak answer names a person or an attitude: "the engineer did not check", "the team was careless". Go one level up. Ask what in the system made the check optional or invisible.

### Test each step

Ask: if a different person had made this change, would the same chain happen? If yes, you are at a system cause. If no, you are still describing a person, so ask one more why.

### Worked chain

Impact: checkout returned errors for 47 minutes.

- Why 1: Checkout returned errors because the connection pool was exhausted at 2026-11-18T09:14Z.
- Why 2: The pool size fell from 200 to 40 because the staging value was active in production.
- Why 3: Production inherited the staging value because profile merges are applied by default, and the template does not mark the field as environment-specific.
- Why 4: The change reached all regions at once because the pipeline has no staged rollout for configuration files.
- Why 5: Configuration was left out of the rollout policy when it was written, so it was treated as low risk.

Root cause line: "Configuration changes skip the staged rollout that code uses, and profile merges can carry a staging value into production without a check."

Each why is a condition. The fix for why 4 and why 5 is an action with an owner role. The fix for why 3 is a template change.

### Two causes

Some incidents have two chains: one for the trigger and one for the detection gap. Write two chains, each with five whys. Give each root cause its own actions. Do not fold a detection gap into the trigger chain.

## Trigger and root cause are different things

| Trigger | Root cause |
|---|---|
| The event that started the incident | The condition that let the event do harm |
| Often a change, a load spike, or a failure | A gap in a check, default, policy or signal |
| Can be a person's action | Never a person's name |

A postmortem with a trigger and no root cause has an action that only prevents the same trigger. The next change will find a new trigger.
