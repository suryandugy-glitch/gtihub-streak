"""Built-in library of short, accurate developer tips.

Used when no ANTHROPIC_API_KEY is set (or the API is unavailable), so daily notes
are still real, useful content instead of placeholder text. Add your own freely:
each entry is (title, markdown body).
"""

TIPS = [
    (
        "Undo the last commit but keep your changes",
        r"""`git reset --soft HEAD~1` moves the branch back one commit but leaves your changes staged, so you can fix the message or split the work.

```bash
git reset --soft HEAD~1   # keep changes staged
git reset --mixed HEAD~1  # keep changes, unstaged
```

Avoid `--hard` unless you really want to discard the work.""",
    ),
    (
        "Stash untracked files too",
        r"""`git stash` ignores untracked files by default. Add `-u` to include them and `-m` to name the stash.

```bash
git stash push -u -m "wip: login form"
git stash list
git stash pop
```""",
    ),
    (
        "Recover lost commits with git reflog",
        r"""The reflog records where HEAD has been, so commits that look lost after a bad reset or rebase can usually be recovered.

```bash
git reflog
git switch -c rescue <sha>
```

Entries are eventually pruned, so recover soon after the mistake.""",
    ),
    (
        "Find a breaking commit with git bisect",
        r"""Bisect does a binary search through history to find the commit that introduced a bug.

```bash
git bisect start
git bisect bad            # current commit is broken
git bisect good v1.2.0    # a known good tag
# test, then mark each step good or bad until git names the culprit
git bisect reset
```""",
    ),
    (
        "Fail fast in Bash scripts",
        r"""```bash
#!/usr/bin/env bash
set -euo pipefail
```

`-e` exits on errors, `-u` errors on unset variables, and `pipefail` makes a pipeline fail if any command in it fails.""",
    ),
    (
        "Run commands in parallel with xargs",
        r"""```bash
find . -name '*.log' -print0 | xargs -0 -n1 -P4 gzip
```

`-P4` runs up to four processes at once. Using `-print0` with `-0` keeps filenames that contain spaces safe.""",
    ),
    (
        "Cache expensive calls with functools.lru_cache",
        r"""```python
from functools import lru_cache

@lru_cache(maxsize=None)
def fib(n):
    return n if n < 2 else fib(n - 1) + fib(n - 2)
```

The decorator memoizes results by arguments, turning the exponential recursion above into linear time. Arguments must be hashable.""",
    ),
    (
        "Use pathlib instead of string paths",
        r"""```python
from pathlib import Path

for p in Path('logs').glob('*.txt'):
    print(p.stem, p.stat().st_size)

text = Path('notes.md').read_text(encoding='utf-8')
```

Paths compose with `/` and behave the same across operating systems.""",
    ),
    (
        "Count things with collections.Counter",
        r"""```python
from collections import Counter

words = 'a b a c b a'.split()
print(Counter(words).most_common(2))  # [('a', 3), ('b', 2)]
```

`Counter` is a dict subclass built for tallying, with handy methods like `most_common`.""",
    ),
    (
        "Latest row per group with ROW_NUMBER()",
        r"""```sql
SELECT *
FROM (
  SELECT o.*,
         ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY created_at DESC) AS rn
  FROM orders o
) t
WHERE rn = 1;
```

The window function numbers rows within each customer, newest first, so `rn = 1` is each customer's latest order.""",
    ),
    (
        "Read query plans with EXPLAIN ANALYZE",
        r"""```sql
EXPLAIN ANALYZE SELECT * FROM users WHERE email = 'a@example.com';
```

Compare estimated and actual row counts and look for sequential scans on large tables; an index on `email` usually turns that into an index scan. Note that `ANALYZE` really executes the query.""",
    ),
    (
        "Idempotent HTTP methods",
        r"""GET, PUT and DELETE are idempotent: repeating the same request leaves the server in the same state. POST is not, so retrying it can create duplicates unless you add an idempotency key.

```http
POST /payments
Idempotency-Key: 7f9c2d1e-0000-0000-0000-000000000000
```""",
    ),
    (
        "?? versus || in JavaScript",
        r"""```js
const a = 0 || 10;   // 10 (0 is falsy)
const b = 0 ?? 10;   // 0  (only null/undefined fall through)
```

Use `??` for defaults when `0`, `''` or `false` are valid values.""",
    ),
    (
        "Promise.all versus Promise.allSettled",
        r"""`Promise.all` rejects as soon as one promise rejects. `Promise.allSettled` waits for all of them and reports each outcome.

```js
const results = await Promise.allSettled([fetchA(), fetchB()]);
results.forEach(r => console.log(r.status));
```""",
    ),
    (
        "Smaller images with Docker multi-stage builds",
        r"""```dockerfile
FROM node:22 AS build
WORKDIR /app
COPY . .
RUN npm ci && npm run build

FROM node:22-slim
COPY --from=build /app/dist /app
CMD ["node", "/app/server.js"]
```

Only the final stage ships, so build tools stay out of the image.""",
    ),
    (
        "Greedy versus lazy regex",
        r"""```python
import re
html = '<b>one</b><b>two</b>'
re.findall(r'<b>.*</b>', html)   # ['<b>one</b><b>two</b>']
re.findall(r'<b>.*?</b>', html)  # ['<b>one</b>', '<b>two</b>']
```

Adding `?` makes the quantifier match as little as possible.""",
    ),
    (
        "Parameterize SQL queries",
        r"""```python
cur.execute('SELECT * FROM users WHERE email = %s', (email,))
```

Passing values separately from the SQL text prevents SQL injection. Never build queries by formatting strings with user input.""",
    ),
    (
        "Parametrize tests with pytest",
        r"""```python
import pytest

@pytest.mark.parametrize('a,b,expected', [(1, 2, 3), (0, 0, 0), (-1, 1, 0)])
def test_add(a, b, expected):
    assert a + b == expected
```

One test function runs once per case and reports each case separately.""",
    ),
    (
        "Cache dependencies in CI",
        r"""Restoring a dependency cache can cut CI time noticeably. With GitHub Actions, `actions/setup-node` can cache npm for you:

```yaml
- uses: actions/setup-node@v4
  with:
    node-version: 22
    cache: npm
```""",
    ),
    (
        "Dataclasses for simple data containers",
        r"""```python
from dataclasses import dataclass

@dataclass(frozen=True)
class Point:
    x: float
    y: float
```

You get `__init__`, `__repr__` and `__eq__` for free, and `frozen=True` makes instances immutable and hashable.""",
    ),
]
