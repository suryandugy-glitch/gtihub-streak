#!/usr/bin/env python3
"""Daily AI contribution: asks Claude for a short "TIL" note and saves it.

- Dependency-free (standard library only).
- Reads ANTHROPIC_API_KEY from the environment (a GitHub Actions secret).
- If the API call fails for any reason, writes a plain fallback note so the
  daily commit (and your streak) never breaks.
"""
import datetime
import json
import os
import urllib.request
import zoneinfo

API_URL = "https://api.anthropic.com/v1/messages"
MODEL = os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-5-5")

# Topics rotate by day of year. Edit freely.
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
]


def ask_claude(topic: str, date: str) -> str:
    prompt = (
        f"Write a short, accurate 'Today I Learned' note (120-180 words) about {topic}. "
        f"Use Markdown: a one-line title starting with '# ', a brief explanation, "
        f"and one small code or command example. Date: {date}. "
        "Do not mention that you are an AI."
    )
    body = json.dumps(
        {
            "model": MODEL,
            "max_tokens": 600,
            "messages": [{"role": "user", "content": prompt}],
        }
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
        data = json.load(resp)
    return data["content"][0]["text"].strip()


def main() -> None:
    now = datetime.datetime.now(zoneinfo.ZoneInfo("Asia/Kolkata"))
    date = now.strftime("%Y-%m-%d")
    topic = TOPICS[now.timetuple().tm_yday % len(TOPICS)]

    try:
        note = ask_claude(topic, date)
        source = "ai"
    except Exception as exc:  # network error, bad key, rate limit, etc.
        note = f"# Daily note {date}\n\nTopic: {topic}\n\n(AI unavailable today: {type(exc).__name__}.)"
        source = "fallback"

    os.makedirs("notes", exist_ok=True)
    with open(f"notes/{date}.md", "w", encoding="utf-8") as f:
        f.write(note + "\n")

    with open("streak.log", "a", encoding="utf-8") as f:
        f.write(f"{now.strftime('%Y-%m-%d %H:%M:%S %Z')} - daily streak ({source})\n")

    print(f"Wrote notes/{date}.md using {source}")


if __name__ == "__main__":
    main()
