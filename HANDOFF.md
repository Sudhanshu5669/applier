# Handoff

Where the project stands, for the next session (yours, a teammate's, or the cloud watcher's).
Read this first; update it before you finish. Personal resume status lives in `me/NOTES.md`
on each person's machine, never here.

_Last updated: 2026-10-15 (setup session)._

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
- Sheet created with the Live tab only (34 rows). Applied by already set for Tower AI/ML intern,
  Rubrik winter intern, ION LDP, PayPal intern (Sudhanshu, from the old shortlist).
- Resume pipeline: `templates/resume/preamble.tex` (Jake's layout, CMU Serif, fake small caps so
  ATS text extracts cleanly) + `scripts/build_resume.py` (Tectonic, one-page check, refuses
  anything outside `me/`).

Not working yet:
1. **Google Sheets connector** isn't connected on the owner's claude.ai account (only Drive and
   Claude Docs show up). Until it is, nothing can edit the Sheet: the first tab is still named
   "Untitled", and the Backup/Watch/New finds/Changelog/Guide tabs, the Applied by dropdown and
   colours are missing (`team.toml` `setup_pending = true`). Once connected, attach it to the
   routine (RemoteTrigger update → `mcp_connections`) and restart local Claude Code.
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

1. **First thing next session:** the owner says connectors are attached with senpaikazuki5669@gmail.com
   and restarted Claude Code. Check with ToolSearch for Google Sheets tools (get_values,
   update_values, update_spreadsheet). If they're there: finish the Sheet layout in place (step 2),
   then attach the Sheets connector to the routine (RemoteTrigger update → `mcp_connections`; the
   /schedule skill lists connector uuids). If only Drive tools show, the Sheets connector isn't
   actually connected; Google Sheets is a separate entry from Google Drive in claude.ai connectors.
2. When Sheets is connected: finish the Sheet layout (see `scripts/new_sheet.py` for the intended
   design), set `setup_pending = false`.
3. Abhinav: accept the repo invite, clone, `brew install tectonic poppler`, run `/onboard`.
   That adds his `[[members]]` block; then rescan so `Fits` includes him.
4. Work through the 43 roles in `review` (or let the watcher do 15 per run).
5. Set up the weekly `/discover` (a second routine, or run it by hand).
