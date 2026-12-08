# Contributing

## Changing a check
1. Edit the check in `scripts/check_postmortem.py`. Each check adds one OK, WARN or FAIL row.
2. Update the matching rule in `SKILL.md` and the layout note in `references/action-items-guide.md` or `references/timeline-and-5-whys.md` if the layout changes.
3. Run the checker on both samples. The good sample must score 100 and the bad one must still FAIL.

## Testing
```sh
python -I scripts/check_postmortem.py scripts/examples/postmortem.sample.md
python -I scripts/check_postmortem.py scripts/examples/postmortem.bad.md
```

## Style
Plain words. No em or en dashes in skill text, examples or the checker's messages. Examples are invented and name no company or person.
