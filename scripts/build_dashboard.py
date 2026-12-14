#!/usr/bin/env python3
"""Builds docs/data.json for the dashboard from streak.log and notes/.

Run by the workflow right before each commit, so the dashboard always reflects
the latest state. Standard library only.
"""
import datetime
import glob
import json
import os
import re
import zoneinfo

LINE = re.compile(r"^(\d{4}-\d{2}-\d{2}) (\d{2}:\d{2}:\d{2}) IST\b")


def main() -> None:
    now = datetime.datetime.now(zoneinfo.ZoneInfo("Asia/Kolkata"))
    today = now.date()

    daily = {}
    last_commit = None
    if os.path.exists("streak.log"):
        with open("streak.log", encoding="utf-8") as f:
            for line in f:
                m = LINE.match(line)
                if m:
                    daily[m.group(1)] = daily.get(m.group(1), 0) + 1
                    last_commit = f"{m.group(1)}T{m.group(2)}+05:30"

    days = sorted(datetime.date.fromisoformat(d) for d in daily)
    have = set(days)

    # Current streak: consecutive days ending today (or yesterday if today is empty).
    cur = 0
    day = today if today in have else today - datetime.timedelta(days=1)
    while day in have:
        cur += 1
        day -= datetime.timedelta(days=1)

    # Longest streak ever.
    longest = run = 0
    prev = None
    for d in days:
        run = run + 1 if prev and (d - prev).days == 1 else 1
        longest = max(longest, run)
        prev = d

    notes = sorted(glob.glob("notes/*.md"), reverse=True)
    recent = []
    for path in notes[:8]:
        title = os.path.basename(path)
        try:
            with open(path, encoding="utf-8") as f:
                first = f.readline().strip()
            if first.startswith("# "):
                title = first[2:]
        except OSError:
            pass
        recent.append({"date": os.path.basename(path)[:10], "title": title,
                       "file": path})

    data = {
        "generated": now.isoformat(timespec="seconds"),
        "today": today.isoformat(),
        "last_commit": last_commit,
        "streak": cur,
        "longest": longest,
        "total_commits": sum(daily.values()),
        "days_active": len(daily),
        "total_notes": len(notes),
        "daily": daily,
        "recent": recent,
    }
    os.makedirs("docs", exist_ok=True)
    with open("docs/data.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
        f.write("\n")
    print(f"Dashboard data: streak={cur}, commits={data['total_commits']}, notes={len(notes)}")


if __name__ == "__main__":
    main()
