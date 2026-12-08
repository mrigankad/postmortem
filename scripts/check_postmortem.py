#!/usr/bin/env python3
"""Lint a blameless postmortem written in markdown.

Usage:
    python check_postmortem.py postmortem.md

Required sections, matched by keyword under "## " headings: Summary, Impact,
Timeline, Root cause, What went well, What went badly, Action items. The title
is the first "# " heading.

Checks:
- Timeline entries carry ISO-8601 UTC timestamps such as 2026-12-01T10:32Z,
  and the timestamps run in ascending order.
- Impact states numbers (users, minutes, requests, money).
- Root cause carries five whys ("Why 1:" to "Why 5:").
- Each action item has an owner (a role), a priority (P0 to P3) and a due
  date (YYYY-MM-DD) that is not before the incident started.
- Blame wording ("should have", "careless", "failed to", "forgot to",
  "negligent", "human error") is flagged for rewrite.
- Placeholders (TBD, TODO, TBC) are flagged.

Priority scale: P0 customer impact now, fix within a week; P1 fix this sprint;
P2 fix this quarter; P3 worth doing, no date pressure.

Exit code is always 0. The report prints OK, WARN and FAIL lines and a score.
Score: OK counts 1, WARN counts 0.5, FAIL counts 0, divided by all checks.
"""
import argparse
import re
from datetime import datetime

REQUIRED = [
    ("summary", ["summary"]),
    ("impact", ["impact"]),
    ("timeline", ["timeline"]),
    ("root cause", ["root cause"]),
    ("what went well", ["went well"]),
    ("what went badly", ["went badly", "went wrong"]),
    ("action items", ["action item"]),
]
TS_CANDIDATE_RE = re.compile(r"\b\d{4}-\d{2}-\d{2}(?:T|\s)\d{1,2}:\d{2}(?::\d{2})?\S*")
TS_STRICT_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(?::\d{2})?Z$")
CLOCK_RE = re.compile(r"\b\d{1,2}:\d{2}\b")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
PRIO_RE = re.compile(r"(?i)^P[0-3]\b")
ROLE_RE = re.compile(
    r"(?i)\b(lead|engineer|owner|manager|on-call|commander|incident|operator|architect|"
    r"sre|developer|admin|director|officer|reviewer|coordinator|specialist|head|support|"
    r"analyst|security|product|designer|qa|counsel|vp|cto|ciso)\b"
)
VAGUE_OWNERS = {"team", "everyone", "all", "tbd", "tbc", "someone", "anyone", "n/a",
                "none", "people", "group", "everybody"}
NO_DATE = {"", "tbd", "tbc", "none", "n/a", "-", "~", "?"}
WHY_RE = re.compile(r"(?i)^\s*(?:[-*]\s*|\d+\.\s*)?(?:\*\*)?why\b")
BLAME_PATTERNS = [
    (re.compile(r"(?i)\bshould have\b"), "should have"),
    (re.compile(r"(?i)\bcareless(?:ly|ness)?\b"), "careless"),
    (re.compile(r"(?i)\bfailed to\b"), "failed to"),
    (re.compile(r"(?i)\bforgot to\b"), "forgot to"),
    (re.compile(r"(?i)\bnegligen(?:t|tly|ce)\b"), "negligent"),
    (re.compile(r"(?i)\bhuman error\b"), "human error"),
]
PLACEHOLDER_RE = re.compile(r"(?i)\b(tbd|tbc|todo)\b|\[add:")


class Report:
    def __init__(self):
        self.rows = []

    def add(self, status, msg):
        self.rows.append((status, msg))

    def score(self):
        total = len(self.rows)
        if not total:
            return 0
        ok = sum(1 for s, _ in self.rows if s == "OK")
        warn = sum(1 for s, _ in self.rows if s == "WARN")
        return round(100 * (ok + 0.5 * warn) / total)


def parse(text):
    """Return the title, a list of [heading, body lines] for each "## " section, and all lines."""
    title = ""
    sections = []
    lines = text.splitlines()
    for raw in lines:
        line = raw.rstrip()
        if line.startswith("# ") and not title:
            title = line[2:].strip()
        elif line.startswith("## "):
            sections.append([line[3:].strip(), []])
        elif sections:
            sections[-1][1].append(line)
    return title, sections, lines


def find(sections, keys):
    for heading, body in sections:
        low = heading.lower()
        if any(k in low for k in keys):
            return body
    return None


def parse_ts(s):
    """Return a datetime for a strict ISO-8601 UTC stamp, or None."""
    if not TS_STRICT_RE.match(s):
        return None
    core = s[:-1]
    for fmt in ("%Y-%m-%dT%H:%M:%S", "%Y-%m-%dT%H:%M"):
        try:
            return datetime.strptime(core, fmt)
        except ValueError:
            pass
    return None


def check_sections(sections, r):
    for label, keys in REQUIRED:
        body = find(sections, keys)
        if body is None:
            r.add("FAIL", f"missing section: {label}")
        elif not any(line.strip() for line in body):
            r.add("FAIL", f"section is empty: {label}")
        else:
            r.add("OK", f"section present: {label}")


def check_timeline(body, r):
    """Return the parsed timestamps in order of appearance."""
    if not body:
        return []
    stamps, bad_format, no_stamp, out_of_order = [], [], [], []
    prev = None
    in_table = False
    for n, line in enumerate(body, 1):
        s = line.strip()
        if s.startswith("|"):
            if not in_table:
                in_table = True  # header row of a table
                continue
            if re.match(r"^\|?\s*:?-{3,}", s):
                continue  # separator row
        else:
            in_table = False
            if not re.match(r"^(?:[-*]|\d+\.)\s", s):
                continue
        found = TS_CANDIDATE_RE.findall(s)
        if not found:
            if CLOCK_RE.search(s):
                bad_format.append(f"line {n}: time without an ISO date")
            else:
                no_stamp.append(str(n))
            continue
        raw = found[0].rstrip(".,;:)|*`")
        when = parse_ts(raw)
        if when is None:
            bad_format.append(f"line {n}: '{raw}'")
            continue
        if prev is not None and when < prev:
            out_of_order.append(str(n))
        prev = when
        stamps.append(when)

    if not stamps and not bad_format:
        r.add("FAIL", "timeline has no timestamped entries")
    elif bad_format:
        r.add("FAIL", "timeline timestamps not ISO-8601 UTC (use 2026-12-01T10:32Z): "
              + "; ".join(bad_format[:4]))
    else:
        r.add("OK", f"timeline timestamps are ISO-8601 UTC ({len(stamps)} entries)")
    if out_of_order:
        r.add("FAIL", "timeline out of order at line(s) " + ", ".join(out_of_order[:6]))
    elif stamps:
        r.add("OK", "timeline timestamps are in order")
    if no_stamp:
        r.add("WARN", "timeline entries without a timestamp at line(s) " + ", ".join(no_stamp[:6]))
    elif stamps:
        r.add("OK", "every timeline entry has a timestamp")
    return stamps


def check_impact(body, r):
    if body is None:
        return
    if re.search(r"\d", " ".join(body)):
        r.add("OK", "impact states numbers")
    else:
        r.add("WARN", "impact has no numbers; give users affected, duration and failed requests or orders")


def check_whys(body, r):
    if body is None:
        return
    count = sum(1 for line in body if WHY_RE.match(line))
    if count == 0:
        r.add("FAIL", "root cause has no five whys (use lines 'Why 1:' to 'Why 5:')")
    elif count < 5:
        r.add("WARN", f"root cause shows {count} of 5 whys")
    else:
        r.add("OK", "root cause shows five whys")


def parse_actions(body):
    """Return one text record per action item: a top-level bullet with its continuation, or a table row."""
    records = []
    if not body:
        return records
    cur = None
    header = None
    in_table = False
    for line in body:
        s = line.strip()
        if s.startswith("|"):
            if cur is not None:
                records.append(cur)
                cur = None
            if not in_table:
                in_table = True
                header = [c.strip().lower() for c in s.strip("|").split("|")]
                continue
            if re.match(r"^\|?\s*:?-{3,}", s):
                continue
            cells = [c.strip() for c in s.strip("|").split("|")]
            records.append(" | ".join(f"{h}: {c}" for h, c in zip(header, cells)))
            continue
        in_table = False
        if re.match(r"^(?:[-*]|\d+\.)\s+", line):
            if cur is not None:
                records.append(cur)
            cur = s
        elif cur is not None and s:
            cur += " | " + s
    if cur is not None:
        records.append(cur)
    return records


def field(text, key):
    m = re.search(r"(?i)\b" + key + r"\s*:\s*([^|]+)", text)
    if not m:
        return None
    return m.group(1).strip().strip("*_ ").strip()


def check_actions(body, start, r):
    records = parse_actions(body)
    if not records:
        r.add("FAIL", "no action items found")
        return
    r.add("OK", f"{len(records)} action items found")
    for i, rec in enumerate(records, 1):
        clip = re.sub(r"^(?:[-*]|\d+\.)\s+", "", rec).split(" | ")[0][:40]
        problems = []
        owner = field(rec, "owner")
        if not owner:
            problems.append(("FAIL", "no owner"))
        elif owner.lower() in VAGUE_OWNERS:
            problems.append(("WARN", f"owner '{owner}' is not a role"))
        elif not ROLE_RE.search(owner):
            problems.append(("WARN", f"owner '{owner}' does not read as a role; name the role"))
        prio = field(rec, "priority")
        if not prio:
            problems.append(("FAIL", "no priority"))
        elif not PRIO_RE.match(prio):
            problems.append(("WARN", f"priority '{prio}' is not P0 to P3"))
        due = field(rec, r"due(?: date)?")
        if due is None or due.lower() in NO_DATE:
            problems.append(("FAIL", "no due date"))
        elif not DATE_RE.match(due):
            problems.append(("WARN", f"due date '{due}' is not YYYY-MM-DD"))
        else:
            try:
                due_day = datetime.strptime(due, "%Y-%m-%d").date()
            except ValueError:
                problems.append(("WARN", f"due date '{due}' is not a real date"))
            else:
                if start is not None and due_day < start.date():
                    problems.append(("WARN", "due date is before the incident started"))
        worst = "OK"
        if any(lv == "FAIL" for lv, _ in problems):
            worst = "FAIL"
        elif problems:
            worst = "WARN"
        detail = "; ".join(msg for _, msg in problems) or "owner role, priority and due date present"
        r.add(worst, f"action {i} ({clip}): {detail}")


def check_blame(lines, r):
    hits = []
    for n, line in enumerate(lines, 1):
        for rx, word in BLAME_PATTERNS:
            if rx.search(line):
                hits.append((n, word))
    if not hits:
        r.add("OK", "no blame wording found")
        return
    for n, word in hits:
        r.add("WARN", f"line {n}: blame wording '{word}'; rewrite as a system condition")


def lint(text, r):
    title, sections, lines = parse(text)
    if title:
        r.add("OK", "title present")
    else:
        r.add("WARN", "no title; add a '# ' heading")
    check_sections(sections, r)
    stamps = check_timeline(find(sections, ["timeline"]), r)
    start = min(stamps) if stamps else None
    check_impact(find(sections, ["impact"]), r)
    check_whys(find(sections, ["root cause"]), r)
    check_actions(find(sections, ["action item"]), start, r)
    check_blame(lines, r)
    hits = [n for n, line in enumerate(lines, 1) if PLACEHOLDER_RE.search(line)]
    if hits:
        r.add("WARN", f"placeholder text (TBD, TODO, TBC) at line(s) "
              + ", ".join(str(n) for n in hits[:6]) + "; resolve before publishing")
    else:
        r.add("OK", "no placeholders left")


def main():
    parser = argparse.ArgumentParser(description="Lint a blameless postmortem (.md).")
    parser.add_argument("path", help="postmortem.md")
    args = parser.parse_args()
    r = Report()
    try:
        with open(args.path, encoding="utf-8") as fh:
            text = fh.read()
        lint(text, r)
    except OSError as exc:
        r.add("FAIL", f"could not read postmortem: {exc}")
    for status, msg in r.rows:
        print(f"{status:<5} {msg}")
    ok = sum(1 for s, _ in r.rows if s == "OK")
    warn = sum(1 for s, _ in r.rows if s == "WARN")
    fail = sum(1 for s, _ in r.rows if s == "FAIL")
    print(f"\nScore: {r.score()}/100  (OK {ok}, WARN {warn}, FAIL {fail})")


if __name__ == "__main__":
    main()
