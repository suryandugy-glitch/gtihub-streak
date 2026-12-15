# github-streak

![The Streak desk](docs/preview.png)

**Live page: https://suryandugy-glitch.github.io/gtihub-streak/**

A small GitHub Actions setup that commits a short "Today I Learned" note a few
times a day, authored as you, so your contribution graph stays active. A
pixel-art desk page shows how it is doing: current streak, a calendar, the
latest notes, a countdown to the next check, and a little person who works at
the desk, reads the notes off the shelf and goes to sleep if the commits stop.

> This keeps the streak going. It does not represent real coding work.

## Turn on the page

GitHub Pages needs one switch, once:

1. Open the repo on GitHub, then **Settings → Pages**.
2. Under **Source**, choose **Deploy from a branch**.
3. Pick branch `main` and folder `/docs`, then **Save**.

After about a minute the page is live at the address above. Put the same link
in the repo's **About** box (the gear icon on the repo's front page) so it sits
at the top of the repo.

## What the page does

- The window outside the room follows the real time in India: sunrise, day,
  dusk, night with stars. The Auto, Day, Dusk and Night buttons let you look at
  the others.
- She types at the desk, and every so often gets up to water the plant, read a
  book or wave. Click her. Click the bookshelf to read the latest note. Click
  the plant. Click her five times quickly for confetti.
- Her mood follows the commits. Working when the last commit is recent, asleep
  after about 30 hours, worried after about 54 hours.
- Windows can be dragged. Double-click a title bar to roll a window up. The
  Window menu tidies them back. Sound effects are off until you turn them on.
- The Link window has a copy button, a share button on phones, and a link to
  the repository.
- Add `?h=22` to the address to preview a time of day, for example 10 pm.

## How the commits work

- Four checks a day (about 8:47 am, 2:13 pm, 7:41 pm and 9:37 pm India time),
  each starting after a short random delay. The first three commit only some of
  the time, up to three commits a day. The last one commits only if nothing has
  been committed yet that day.
- Each commit adds a note in `notes/` and a line in `streak.log`, with a message
  like `docs: add TIL note on <title>`.
- Notes come from Claude when an `ANTHROPIC_API_KEY` secret is set. Otherwise
  they come from the tips in `scripts/tips.py`. Add your own tips there.
- Commits use your GitHub username and your GitHub no-reply email
  (`ID+USERNAME@users.noreply.github.com`), which is always linked to your
  account. Nothing is backdated, everything goes to the default branch, and the
  only action used is the official `actions/checkout`.
- Each run re-enables the workflow, which helps against GitHub switching off
  schedules after 60 days of repository inactivity.
- Editing `.github/workflows/daily-commit.yml` starts one extra run, by design.

## Settings (Settings → Secrets and variables → Actions)

- Secret `ANTHROPIC_API_KEY`: notes written by Claude. API use is billed
  separately and one short note costs very little.
- Variables `GIT_NAME` and `GIT_EMAIL`: use another name or email. The email
  must be verified on your GitHub account.
- Settings → Actions → General → Workflow permissions: **Read and write**.
- If the repo is private, turn on **Private contributions** in your profile's
  contribution settings. Pages on a private repo needs a paid plan.

## Run it by hand

Actions tab → **Daily streak commit** → **Run workflow**. A manual run always
commits.

## Troubleshooting

**Commits do not show on the contribution graph.** The commit email must be
linked to your account (the default no-reply address is). The repo must not be a
fork and the commit must be on the default branch. The graph uses UTC dates and
can lag a few minutes.

**A run failed.** Open Actions, the run, then the **streak** job and the step
with the red cross. A 403 on push means workflow permissions are read-only.
Fix that and use **Re-run all jobs**.

**Scheduled runs stopped.** Actions tab → **Daily streak commit** → **Enable
workflow**, or `gh workflow enable "Daily streak commit"` and then
`gh workflow run "Daily streak commit"`.

**Use an outside timer as a backup.** A service such as cron-job.org can start
the workflow every day with a `POST` to
`https://api.github.com/repos/suryandugy-glitch/gtihub-streak/actions/workflows/daily-commit.yml/dispatches`
with the headers `Accept: application/vnd.github+json`,
`Authorization: Bearer YOUR_TOKEN` and `X-GitHub-Api-Version: 2022-11-28`, and
the body `{"ref":"main"}`. Make `YOUR_TOKEN` a fine-grained token limited to this
repo with **Actions: Read and write**, and give it an expiry.

**The page says it could not load data.** Open it from its Pages address, not
from a saved file, and make sure `docs/data.json` exists in the repo.

## Files

```
.github/workflows/daily-commit.yml   schedule and commit logic
scripts/ai_daily.py                  decides whether to commit, writes the note
scripts/tips.py                      built-in tips used without an API key
scripts/build_dashboard.py           builds docs/data.json for the page
docs/index.html                      the desk page (no build step)
docs/fonts/                          DotGothic16 and Jersey 15 (SIL Open Font License)
notes/                               the daily notes
streak.log                           one line per commit
```
