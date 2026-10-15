# Applier

A shared job hunt for 2027 CS graduates in India. A watcher scans about 70 company job
boards every day for entry-level roles (intern, new grad, SDE-1, 0–2 years) and adds
them to one shared Google Sheet. Each person marks what they applied to in the
**Applied by** column and makes their own tailored resumes on their own machine.

**Sheet:** see `team.toml` → `[sheet].url`

## Joining (teammate setup)

1. Ask the sheet owner to share the Sheet with your Google account and invite you to this repo.
2. `git clone` this repo, then `brew install tectonic poppler`.
3. In claude.ai → Settings → Connectors, connect **Google Drive** and **Google Sheets**.
4. Open Claude Code in this folder and run `/onboard`. It asks you some questions, sets up your
   private `me/` folder (git-ignored: your resume never leaves your machine), and adds your
   search filters to `team.toml`.

## Commands

| Command | What it does |
|---|---|
| `/scan-jobs` | Scan all boards now and update the Sheet (the daily watcher runs this too) |
| `/tailor-resume` | Make tailored resumes for your open, not-yet-applied rows |
| `/discover` | Find new companies and queue them in the Sheet's **New finds** tab |
| `/onboard` | Set up the person on this machine |

Scripts run on plain Python 3.11+ with no packages: `python3 scripts/scan.py --dry-run`.
