# Action items guide

Each action item needs four things: what changes, who owns the change, how soon it must land, and which finding it closes. The checker reads the owner, priority and due date. The finding link is for the reader.

## Fields

| Field | Rule | Example |
|---|---|---|
| Action | One sentence. A verb and a changed system. | Stage configuration changes through the canary rollout. |
| Owner | A role, not a team name or a person | Deploy pipeline owner |
| Priority | P0, P1, P2 or P3, from the scale below | P1 |
| Due date | YYYY-MM-DD, after the incident date | 2026-12-18 |
| Closes | The why number, timeline row or what-went-badly line it answers | Why 4 |

## Priority scale

| Priority | Meaning | Window |
|---|---|---|
| P0 | Customers are still exposed, or the same failure can happen again today | Start now; done within a week |
| P1 | The failure can recur, and the fix belongs in the next sprint | Done within two weeks |
| P2 | Real but lower risk; needs planning | Done within the quarter |
| P3 | Worth doing for detection, records or tidiness; no date pressure | Set a review date; due within the quarter |

Pick the priority from the risk of recurrence, not from how much work the fix is. A small fix to a P0 gap is still P0.

## Owner roles

Use a role that can act without asking someone else for permission. Common roles:

- on-call lead
- deploy pipeline owner
- platform engineering lead
- observability lead
- data lead
- security reviewer
- documentation owner
- support operations manager
- product lead

Do not write "team", "everyone", "TBD", "someone" or a personal name. The checker warns on vague owners and on names that do not read as a role.

## Kinds of action

Good postmortems mix these kinds. A list with only "monitor" or only "training" is weak.

- **Prevent**: remove the condition. Example: reject a profile value outside the allowed range.
- **Detect**: notice sooner. Example: route the error alert to the on-call pager.
- **Mitigate**: reduce the harm when it happens again. Example: a rollback that takes under five minutes, tested monthly.
- **Measure**: record a fact that is currently unknown. Example: keep alert mute history for 90 days.
- **Document**: fix a runbook or a link. Pair it with a check, or it will rot again.

## Good and weak actions

| Weak | Better |
|---|---|
| Be more careful with config changes. | Stage configuration changes through the canary rollout as code does. |
| Monitor the alert channel. | Route checkout error alerts to the on-call pager, with the channel as a copy. |
| Improve the runbook. | Fix the runbook link, and add a check that every runbook link resolves. |
| Team to review alerting. | Observability lead to set the alert routing rule and test it with a fire drill. |
| Consider a staging check. | Add a check that rejects a profile value outside the target environment's range. |

## Format the checker reads

Table form:

```markdown
| Action | Owner | Priority | Due date |
|---|---|---|---|
| Stage configuration changes through the canary rollout | Deploy pipeline owner | P1 | 2026-12-18 |
```

Bullet form, with the fields on their own lines:

```markdown
- Stage configuration changes through the canary rollout.
  Owner: deploy pipeline owner
  Priority: P1
  Due: 2026-12-18
```

Each bullet or table row is one action. Keep the field names as shown: Owner, Priority and Due (or Due date).

## Counting and sizing

- Three to eight actions per incident is the usual range.
- Each action closes at least one finding. An action with no finding is a candidate for cutting.
- If more than eight actions are needed, group them into one larger change and name the change in the action.
- Track closure after the review. An action with no date to check is not an action.
