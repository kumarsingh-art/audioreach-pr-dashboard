# AudioReach PR Dashboard

A dashboard of all **open** and **merged** pull requests across every repository in the [AudioReach](https://github.com/AudioReach) GitHub organization.

**Live dashboard:** https://kumarsingh-art.github.io/audioreach-pr-dashboard/

## What it shows

| Column | Description |
|---|---|
| S.No | Row number |
| Repository | The AudioReach repo the PR belongs to |
| PR Description | The PR title |
| PR Link | Link to the PR on GitHub |
| Status | Open or Merged |
| Author | GitHub username of the PR author |
| Created | Date the PR was created |

You can search by text, filter by status or repository, and page through the results (100 per page). Open PRs are listed first, then merged PRs, newest first.

PRs that were closed without being merged are not included.

## How it works

- `build.py` calls the GitHub API for every repo in the organization, collects the PRs, and writes a single self-contained `index.html`.
- `.github/workflows/refresh.yml` runs `build.py` **every 6 hours** (cron `0 */6 * * *`) and commits the updated `index.html`.
- GitHub Pages serves `index.html` from the `main` branch.

The page shows a "Last updated" time (UTC) at the top.

## Refresh manually

Go to **Actions → Refresh PR dashboard → Run workflow**.

## Run locally

Requires Python 3. Without a token, GitHub limits you to 60 API requests per hour, so set `GITHUB_TOKEN` for a full run.

```
set GITHUB_TOKEN=<your token>    # Windows (cmd)
python build.py
```

Then open the generated `index.html` in a browser.

## Setup notes

- Pages: **Settings → Pages**, source is branch `main`, folder `/ (root)`.
- Actions: **Settings → Actions → General → Workflow permissions** must be set to **Read and write permissions** so the workflow can commit.
- Change the organization by editing `ORG` at the top of `build.py`.
