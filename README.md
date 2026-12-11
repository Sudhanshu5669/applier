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


## Evidence & matching (merged from Applier-2)

`applier2/` crawls the person's own GitHub, LinkedIn and site into an evidence profile, embeds it (ONNX bi-encoder),
and matches it requirement by requirement against the open roles the scanner finds. Setup:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
copy templates\me\seeds.toml me\seeds.toml
.venv\Scripts\python -m applier2 run      # crawl -> profile -> jobs -> index -> match
.venv\Scripts\python -m applier2 serve    # local UI on 127.0.0.1:8765
```

**Tailor a resume to a job:** run `start-ui.cmd` (or `python -m applier2 serve --open`), paste the job description and
press *Analyze*. It ranks your projects and bullets against the posting and shows which of its skills you can and can't
back. *Auto-tailor* applies the suggestions; drag cards by the grip to reorder, move projects to and from the bench,
edit text in place (`**bold**`, Ctrl+B), and *Download PDF* (named `<First name> <Role>.pdf`). *Fit to one page* trims the
least relevant bullets. Drafts are kept in `me/studio/`; *Save to library* copies the result to `me/resumes/`.

Skills: `/onboard-evidence`, `/capture-linkedin`, `/match`, `/insights`, `/tailor`, `/parse-jds`, `/log`.
