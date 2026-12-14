# github-streak

A tiny, dependency-free GitHub Actions automation that commits once every day,
authored by **you** (not `github-actions[bot]`), so your contribution graph
stays green. Each day Claude writes a short "Today I Learned" note into
`notes/`, and a timestamp line is added to `streak.log`.

> **Honest note:** this keeps the streak green but does not represent real
> coding work.

## Quick start (drag and drop, no terminal)

1. Unzip `github-streak.zip`.
2. On GitHub: **+ (top right) -> New repository**. Name it `github-streak`,
   choose Private or Public, tick **Add a README? No**, click **Create repository**.
3. On the new empty repo page click **uploading an existing file**.
4. Open the unzipped `github-streak` folder, select **everything inside it**
   (including the hidden `.github` folder) and drag it into the browser.
   - Mac: press `Cmd+Shift+.` in Finder to show hidden folders.
   - Windows: works as-is (enable "Hidden items" in View if `.github` is not shown).
5. Click **Commit changes**.

That's it. Uploading the workflow file triggers one run automatically. Open the
**Actions** tab to watch it, then check the repo for a new `notes/` file and a
commit by you. After that it runs every day at 5:30 PM IST on its own.

If `.github` will not drag in: click **Add file -> Create new file**, type
`.github/workflows/daily-commit.yml` as the name (slashes create folders), and
paste the contents of that file.

### Optional extras

- **AI notes:** add a secret `ANTHROPIC_API_KEY`
  (Settings -> Secrets and variables -> Actions -> Secrets). Without it you
  still get a daily commit with a fallback note.
- **Use your own name/email:** by default commits use your GitHub username and
  your GitHub no-reply email (`ID+USERNAME@users.noreply.github.com`), which
  always counts toward your graph. To use something else, add repository
  variables `GIT_NAME` and `GIT_EMAIL` (Settings -> Secrets and variables ->
  Actions -> Variables). `GIT_EMAIL` must be verified on your account.
- **Private repo:** turn on **Private contributions** in your profile's
  contribution graph settings, or the squares will not show.

## Run it manually

Actions tab -> **Daily streak commit** -> **Run workflow**.

## How it works

- Schedule: `0 12 * * *` (12:00 UTC = 5:30 PM IST) plus manual and first-upload runs.
- `scripts/ai_daily.py` writes `notes/YYYY-MM-DD.md` and a line in `streak.log`.
- The workflow commits `chore: daily streak YYYY-MM-DD` (IST date) to the
  default branch and pushes. No backdating, no other branches, no forks, only
  the official `actions/checkout` action.

## Troubleshooting

### Commits are not appearing on the contribution graph

- The commit email must be linked to your account. The default no-reply email is;
  a custom `GIT_EMAIL` must be verified (Settings -> Emails).
- The repo must not be a fork and the commit must be on the default branch.
- For a private repo, enable **Private contributions**.
- The graph can lag a few minutes.

### Scheduled workflows disabled after 60 days of inactivity

GitHub disables scheduled workflows in repos with no activity for 60 days. The
daily commit normally counts as activity, but if runs ever fail the schedule can
still be disabled.

### Re-enable a disabled workflow

- UI: Actions tab -> **Daily streak commit** -> **Enable workflow**.
- CLI: `gh workflow enable "Daily streak commit"` then
  `gh workflow run "Daily streak commit"`.

### Use an external cron service if the schedule stops

Trigger `workflow_dispatch` daily from a service such as cron-job.org:

- URL: `https://api.github.com/repos/OWNER/github-streak/actions/workflows/daily-commit.yml/dispatches`
- Method: `POST`
- Headers: `Accept: application/vnd.github+json`,
  `Authorization: Bearer YOUR_TOKEN`, `X-GitHub-Api-Version: 2022-11-28`
- Body: `{"ref":"main"}` (your default branch)

Create `YOUR_TOKEN` as a fine-grained personal access token limited to this
repo with **Actions: Read and write**, and set an expiry.

## Files

```
github-streak/
├── .github/workflows/daily-commit.yml
├── scripts/ai_daily.py
├── streak.log
├── README.md
└── .gitignore
```
