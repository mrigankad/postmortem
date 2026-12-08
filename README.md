<p align="center"><img src="assets/logo.png" width="88" alt="postmortem logo"></p>
<h1 align="center">postmortem</h1>
<p align="center">Turns an incident timeline into a blameless postmortem with impact, root cause and owned actions.</p>
<p align="center"><a href="https://github.com/mrigankad/postmortem/releases"><img src="https://img.shields.io/github/v/release/mrigankad/postmortem?color=111111&label=release" alt="release"></a> <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-111111" alt="MIT"></a> <img src="https://img.shields.io/badge/python-3.8%2B-111111?logo=python&logoColor=white" alt="python"> <img src="https://img.shields.io/badge/Claude%20Code-skill-111111?logo=anthropic&logoColor=white" alt="Claude Code skill"></p>
<p align="center"><img src="assets/hero.png" alt="postmortem"></p>
## What it does
Turns an incident timeline and notes into a blameless postmortem: summary, impact with numbers, UTC timeline, root cause with five whys, what went well and badly, and action items with an owner role, priority and due date. Rewrites blame into system terms, such as "the alert was routed to a channel nobody watched". Use when someone says "postmortem", "post-incident review", "incident review", "root cause analysis", or pastes an outage timeline and asks what happened.

## How it works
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

## Install
```sh
git clone https://github.com/mrigankad/postmortem ~/.claude/skills/postmortem
```
Restart Claude Code, then ask for it by name or run `/postmortem`.

## Check the output
Every run ends with a checker pass. You can also run it yourself, no dependencies:
```sh
python scripts/check_postmortem.py scripts/examples/postmortem.bad.md
```

## The rules (17)
| # | Rule |
|---|---|
| 1 | Start from the timeline, not the conclusion |
| 2 | Every time carries a UTC stamp |
| 3 | Impact is counted, not described |
| 4 | The summary states four facts |
| 5 | Name the system, not the person |
| 6 | Keep the trigger and the root cause apart |
| 7 | Five whys end at a condition you can change |
| 8 | What went well is specific and real |
| 9 | What went badly is written as conditions |
| 10 | Every action traces to a finding |
| 11 | Each action has an owner role |
| 12 | Each action has a priority from P0 to P3 |
| 13 | Each action has a due date in YYYY-MM-DD |
| 14 | Actions change the system |
| 15 | Unknowns are stated, not guessed |
| 16 | Blame words are rewritten before the file ships |
| 17 | Do not gold-plate the review |

Full rules with examples are in [SKILL.md](SKILL.md).

## Repo layout
| Path | What |
|---|---|
| `SKILL.md` | the skill Claude loads |
| `references/action-items-guide.md` | action items guide |
| `references/blameless-language.md` | blameless language |
| `references/timeline-and-5-whys.md` | timeline and 5 whys |
| `scripts/check_postmortem.py` | output checker |

## Part of a set
One of a family of Claude Code skills that ship with a checker and a designed README. See also [humanize](https://github.com/mrigankad/humanize).

## Contributing
See [CONTRIBUTING.md](CONTRIBUTING.md).

## License
[MIT](LICENSE)
