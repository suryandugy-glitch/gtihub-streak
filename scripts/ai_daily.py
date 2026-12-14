#!/usr/bin/env python3
"""Daily note generator with human-like variation.

Called several times a day by the workflow. Each call decides whether to commit
this slot (1-3 commits/day at varied times; a late safety-net slot guarantees at
least one). When it commits, it writes a short "Today I Learned" note into
notes/ and prepares an accurate commit message in .commit_msg.

Note source, in order: Claude (if ANTHROPIC_API_KEY is set and works), then the
built-in tip library in tips.py. Standard library only.
"""
import datetime
import glob
import json
import os
import random
import urllib.request
import zoneinfo

from tips import TIPS

API_URL = "https://api.anthropic.com/v1/messages"
MODEL = os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-5-5")

# Maps each cron string in the workflow to a slot number.
SLOTS = {
    "17 3 * * *": 1,    # ~08:47 IST
    "43 8 * * *": 2,    # ~14:13 IST
    "11 14 * * *": 3,   # ~19:41 IST
    "7 16 * * *": 4,    # ~21:37 IST, safety net: commits only if nothing yet today
}
CHANCE = {1: 0.55, 2: 0.35, 3: 0.35}
MAX_PER_DAY = 3

TOPICS = [
    "a useful Git command or workflow",
    "a Linux shell tip",
    "a Python standard-library feature",
    "a JavaScript/TypeScript gotcha",
    "a data structure or algorithm idea",
    "a networking or HTTP concept",
    "a SQL query pattern",
    "a DevOps or CI/CD best practice",
    "a software design principle",
    "a security best practice for developers",
    "a debugging technique",
    "a testing strategy",
    "a Docker or container tip",
    "a regular expression pattern",
    "a performance optimization idea",
    "a code review habit",
]


def recent_titles(limit: int = 25) -> list:
    titles = []
    for path in sorted(glob.glob("notes/*.md"))[-limit:]:
        try:
            with open(path, encoding="utf-8") as f:
                first = f.readline().strip()
            if first.startswith("# "):
                titles.append(first[2:])
        except OSError:
            pass
    return titles


def ask_claude(topic: str, date: str, avoid: list) -> str:
    prompt = (
        f"Write a short, accurate 'Today I Learned' note (120-180 words) about {topic}. "
        "Use Markdown: a one-line title starting with '# ', a brief explanation, "
        f"and one small code or command example. Date: {date}. "
        "Do not mention that you are an AI."
    )
    if avoid:
        prompt += " Pick a different subject from these existing notes: " + "; ".join(avoid) + "."
    body = json.dumps(
        {"model": MODEL, "max_tokens": 600,
         "messages": [{"role": "user", "content": prompt}]}
    ).encode()
    req = urllib.request.Request(
        API_URL,
        data=body,
        headers={
            "content-type": "application/json",
            "x-api-key": os.environ["ANTHROPIC_API_KEY"],
            "anthropic-version": "2023-06-01",
        },
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        text = json.load(resp)["content"][0]["text"].strip()
    if not text.startswith("# "):
        raise ValueError("unexpected note format")
    return text


def library_note(index: int, avoid: list) -> str:
    # Walk forward from index to find a tip whose title was not used recently.
    for step in range(len(TIPS)):
        title, body = TIPS[(index + step) % len(TIPS)]
        if title not in avoid:
            break
    return f"# {title}\n\n{body}\n"


def set_output(key: str, value: str) -> None:
    path = os.environ.get("GITHUB_OUTPUT")
    if path:
        with open(path, "a", encoding="utf-8") as f:
            f.write(f"{key}={value}\n")


def main() -> None:
    now = datetime.datetime.now(zoneinfo.ZoneInfo("Asia/Kolkata"))
    date = now.strftime("%Y-%m-%d")
    os.makedirs("notes", exist_ok=True)
    n_today = len(glob.glob(f"notes/{date}*.md"))

    slot = SLOTS.get(os.environ.get("SCHEDULE", ""))  # None = manual / first upload
    if slot is None:
        commit = True  # manual / first-upload runs always commit
    elif slot == 4:
        commit = n_today == 0
    else:
        commit = n_today < MAX_PER_DAY and random.random() < CHANCE[slot]

    if not commit:
        print(f"Slot {slot}: skipping (already {n_today} commit(s) today).")
        set_output("commit", "false")
        return

    avoid = recent_titles()
    day = now.timetuple().tm_yday
    topic = TOPICS[(day * 3 + n_today * 5 + random.randint(0, 3)) % len(TOPICS)]
    source = "library"
    note = ""
    if os.environ.get("ANTHROPIC_API_KEY"):
        try:
            note = ask_claude(topic, date, avoid)
            source = "ai"
        except Exception as exc:  # bad key, rate limit, network, odd output
            print(f"AI unavailable ({type(exc).__name__}); using built-in tip library.")
    if not note:
        note = library_note(day * 3 + n_today * 7, avoid)

    suffix = "" if n_today == 0 else f"-{n_today + 1}"
    with open(f"notes/{date}{suffix}.md", "w", encoding="utf-8") as f:
        f.write(note + "\n")
    with open("streak.log", "a", encoding="utf-8") as f:
        f.write(f"{now.strftime('%Y-%m-%d %H:%M:%S %Z')} - note added ({source})\n")

    title = next((l[2:].strip() for l in note.splitlines() if l.startswith("# ")), "")
    title = title.replace('"', "").replace("`", "")[:60]
    msg = f"docs: add TIL note on {title}" if title else f"chore: daily note {date}"
    with open(".commit_msg", "w", encoding="utf-8") as f:
        f.write(msg + "\n")

    set_output("commit", "true")
    print(f"Slot {slot}: wrote notes/{date}{suffix}.md ({source}); message: {msg}")


if __name__ == "__main__":
    main()
