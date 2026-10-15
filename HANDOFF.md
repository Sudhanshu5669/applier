# Handoff

Where the project stands, for the next session (yours, a teammate's, or the cloud watcher's).
Read this first; update it before you finish. Personal resume status lives in `me/NOTES.md`
on each person's machine, never here.

_Last updated: 2026-10-15 (Sheet layout session)._

## IDs

| Thing | Value |
|---|---|
| Sheet | "Applier Job Tracker", id `1YsLGpWP9mmmPZ0d5S4ekI-e3frRt91jM-i1iEKGBw0s` (owner: Sudhanshu's Drive), shared with Abhinav as editor |
| Repo | github.com/Sudhanshu5669/applier (private); Abhinav (SinghAbhinav04) invited with write access |
| Cloud watcher | Routine `trig_01XD73m1boqEmbghbQaovvVb` "Applier daily watcher", 8:00 and 18:00 IST (`30 2,12 * * *` UTC), Sonnet 5.5, environment Default `env_01V2GL7YGGnuFkKkZE5MzUQa`. Manage at claude.ai/code/routines |
| Old shortlist | claude.ai/artifact/9zLEkoXZUKWvCWm44fDq5T (superseded by the Sheet) |

## Status

Working:
- `scripts/scan.py` scans 70 boards (Greenhouse, Lever, Ashby, SmartRecruiters, Workday, Eightfold,
  Amazon) in ~1–4 min locally; first full scan found 29 matching roles, plus 5 hand-found ones in
  `data/manual_jobs.json`. 43 plain-titled roles sit in `last_scan.json` → `review`.
- Sheet layout is finished (Google Sheets connector works locally and is attached to the routine).
  Tabs: Live (34 rows), Backup (headers only, no backup-tier roles open yet), Watch (94 companies),
  New finds (empty, Approve? dropdown), Changelog (one "Created" row), Guide. Live and Backup have
  the Applied by dropdown (Sudhanshu / Abhinav / Sudhanshu + Abhinav, not strict), the Posting
  dropdown, grey text for Closed rows, green rows once Applied by is filled, a filter, and a
  frozen header row and first column. Tab sheetIds: Live 1561982816, Backup 1, Watch 2,
  New finds 3, Changelog 4, Guide 5. `team.toml` `setup_pending = false`.
- Applied by is set for Tower AI/ML intern, Rubrik winter intern, ION LDP, PayPal intern
  (Sudhanshu, from the old shortlist).
- Resume pipeline: `templates/resume/preamble.tex` (Jake's layout, CMU Serif, fake small caps so
  ATS text extracts cleanly) + `scripts/build_resume.py` (Tectonic, one-page check, refuses
  anything outside `me/`).

Not yet confirmed:
1. **First watcher run with Sheets attached** is 2026-10-16 08:05 IST. Check its report
   (`RemoteTrigger list_runs` → `get_run_log`) says the Sheet was updated, not "Sheet sync skipped".
   The routine prompt's step 4 (first-time layout) is now inert because `setup_pending = false`.
2. ~~Cloud network~~: fixed. The first watcher run got HTTP 403 from every board; after the owner
   opened network access, the 18:08 UTC run scanned all 70 boards with 0 errors and pushed
   `Scan 2026-10-15: 0 new, 0 closed` to main by itself.

## Decisions (don't relitigate)

- One shared Sheet for Sudhanshu and Abhinav. `Applied by`: a name, or both joined with ` + `.
- Resumes are local only: each person's Claude makes only their own resume from their own `me/`.
  The cloud watcher never makes resumes.
- Abhinav uses his own Claude Code only to discover companies (`/discover`) and for his resumes.
- Main list: India, entry level, ₹12 LPA+ or pay unknown. Backup tab: ₹6–12 LPA. Funded startups
  included. Interns (Jan–Jun 2027) and 2027 full-time both wanted.
- Tailored resume only for live postings.
- `/discover` weekly; new companies wait in the New finds tab for approval.

## Next steps

1. Check the 2026-10-16 morning watcher run (see "Not yet confirmed" above).
2. Abhinav: accept the repo invite, clone, `brew install tectonic poppler`, run `/onboard`.
   That adds his `[[members]]` block; then rescan so `Fits` includes him.
3. Work through the 43 roles in `review` (or let the watcher do 15 per run).
4. Set up the weekly `/discover` (a second routine, or run it by hand).
