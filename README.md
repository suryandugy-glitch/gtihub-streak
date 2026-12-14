# github-streak

![Daily streak commit](https://github.com/suryandugy-glitch/gtihub-streak/actions/workflows/daily-commit.yml/badge.svg)

A small GitHub Actions automation that commits a short "Today I Learned" note
every day, authored by **you** (not `github-actions[bot]`), so your contribution
graph stays active. It runs on GitHub's servers, so nothing needs to be open or
switched on.

> **Honest note:** this keeps the streak going but does not represent real
> coding work.

## Dashboard

A cute live dashboard (streak, activity grid, latest notes, bot status) is in
`docs/` and updates itself on every commit. To turn it on once: Settings ->
Pages -> Source **Deploy from a branch** -> Branch `main`, folder `/docs` ->
Save. It then lives at https://suryandugy-glitch.github.io/gtihub-streak/

## How it works

- Four time slots a day (about 8:47 AM, 2:13 PM, 7:41 PM and 9:37 PM IST), each
  with a small random delay. Each of the first three randomly decides whether to
  commit (up to 3 commits/day). The last slot commits only if nothing has been
  committed yet that day, so there is always at least one.
- Each commit adds a note in `notes/` and a line in `streak.log`, with an
  accurate message like `docs: add TIL note on <title>`.
- Notes come from Claude when an `ANTHROPIC_API_KEY` secret is set, otherwise
  from the built-in tip library in `scripts/tips.py` (20 real developer tips,
  rotated and de-duplicated). Add your own tips there.
- Commits use your GitHub username and your GitHub no-reply email
  (`ID+USERNAME@users.noreply.github.com`), which is always linked to your
  account. Never backdated, always the default branch, no forks, only official
  GitHub Actions (`actions/checkout`).
- Each run re-enables the workflow through the API, which helps stop GitHub from
  disabling the schedule after 60 days without activity.
- Editing `.github/workflows/daily-commit.yml` triggers one extra run (and one
  extra commit) by design.

## Optional settings (Settings -> Secrets and variables -> Actions)

- **Secret `ANTHROPIC_API_KEY`:** AI-written notes (API usage is billed
  separately; one short note costs very little).
- **Variables `GIT_NAME` / `GIT_EMAIL`:** use another name or email. `GIT_EMAIL`
  must be verified on your GitHub account (Settings -> Emails).
- **Workflow permissions:** Settings -> Actions -> General -> Workflow
  permissions -> **Read and write permissions**.
- **Private repo?** Turn on **Private contributions** in your profile's
  contribution graph settings. (This repo is public by default.)

## Run it manually

Actions tab -> **Daily streak commit** -> **Run workflow** (always commits).

## Troubleshooting

### Commits are not appearing on the contribution graph

- The commit email must be linked to your account. The default no-reply email
  is; a custom `GIT_EMAIL` must be verified.
- The repo must not be a fork, and the commit must be on the default branch.
- GitHub's graph uses UTC dates and can lag a few minutes.
- For a private repo, enable **Private contributions**.

### A run failed

Open Actions -> the run -> the **streak** job -> the step with the red cross. A
403 on push means workflow permissions are read-only (see above); fix and use
**Re-run all jobs**.

### Scheduled workflows were disabled (60 days without activity)

- UI: Actions tab -> **Daily streak commit** -> **Enable workflow**.
- CLI: `gh workflow enable "Daily streak commit"` then
  `gh workflow run "Daily streak commit"`.

### External cron as a backup trigger

If the schedule ever stops, trigger `workflow_dispatch` daily from a service such
as cron-job.org:

- URL: `https://api.github.com/repos/suryandugy-glitch/gtihub-streak/actions/workflows/daily-commit.yml/dispatches`
- Method: `POST`
- Headers: `Accept: application/vnd.github+json`,
  `Authorization: Bearer YOUR_TOKEN`, `X-GitHub-Api-Version: 2022-11-28`
- Body: `{"ref":"main"}`

Create `YOUR_TOKEN` as a fine-grained personal access token limited to this repo
with **Actions: Read and write**, and set an expiry.

## Files

```
.github/workflows/daily-commit.yml   the schedule and commit logic
scripts/ai_daily.py                  decides whether to commit; writes the note
scripts/tips.py                      built-in tip library (offline fallback)
notes/                               the daily notes
streak.log                           one line per commit
```
