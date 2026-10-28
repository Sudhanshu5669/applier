---
name: scan-jobs
description: Scan every company's job board for new entry-level India roles, update the shared Google Sheet (new rows, closed postings, changelog), and commit the scan state. Use for the daily watcher run or whenever someone asks to check for new jobs.
---

# Scan jobs and update the Sheet

Read `CLAUDE.md` first (privacy rule, Sheet columns). Read the `google-workspace` skill
and `references/sheets.md` before the first Sheet call.

1. `git pull --rebase` so you have teammates' company additions.
2. Run `python3 scripts/scan.py`. It prints new, closed and to-review roles and writes
   `data/state/last_scan.json`.
3. **Review list** (plain titles whose description gave no level): for up to 15 of them,
   run `python3 scripts/jd.py <id>` and decide. Record every decision in
   `data/state/reviewed.json` as `"<job id>": {"verdict": "ok" | "reject", "why": "<short reason>",
   "date": "YYYY-MM-DD"}`. "ok" means entry level (0–1 years, new grad, or no level stated with
   nothing senior in it); 2+ years, senior signals (mentoring, "deep expertise"), hardware, support
   or presales mean "reject". Then run `python3 scripts/scan.py` again: "ok" roles become normal
   matches and rejected ones stop coming back. Don't put scanned roles in `manual_jobs.json`.
4. **Companies without a board** (`unscanned`): check at most 8 per run, rotating by the
   oldest date in `data/state/web_checks.json` (`{company_id: "YYYY-MM-DD"}`; missing = never).
   Fetch the careers page (from `data/companies.json`) with WebFetch. Add any open
   entry-level India role to `data/manual_jobs.json`; mark a manual job `"status": "closed"`
   when its page is gone. Update `web_checks.json`.
5. **Sheet sync**: `team.toml` has the sheet id.
   - `get_values` on `'Live'!A:Z` and `'Backup'!A:Z`; collect the `Job ID` column into a file.
   - `python3 scripts/sheet_rows.py --existing <file>` gives rows to append, closed ids, and
     changelog rows.
   - Append new rows under the last row of each tab (`update_values`), matching the tab's
     header order. Set `Posting` to `Closed` for closed ids (find the row by Job ID).
   - Append changelog rows to `Changelog`.
   - Never touch `Applied by` or any `Resume:` column.
6. **Email digest** (only for members with `email_digest = true` in `team.toml`, and only when
   Gmail tools are available; otherwise say "Digest skipped: Gmail connector not attached"):
   - From the Live and Backup values read in step 5, write the Job IDs whose `Applied by` contains
     the member's display name to a file, one per line.
   - `python3 scripts/digest.py --member <id> --applied <file> --out digest.json`.
   - If its `ids` list is empty, send nothing. Otherwise send one email with Gmail `send_message`:
     `to` = the member's address given in the routine prompt (never stored in the repo),
     `subject`, `htmlBody` = its `html` and `body` = its plain-text `body`, all exactly as in
     `digest.json` (don't rewrite or summarise them). Never email anyone else.
   - After it is sent, `python3 scripts/digest.py --member <id> --sent digest.json` so those roles
     are not emailed again. Don't commit `digest.json`.
7. Commit and push: `git add data && git commit -m "Scan <date>: <n> new, <m> closed" && git push`.
8. Report in 5 lines or fewer: new roles (company, role, who it fits), closed, errors, digest sent.
   If a board errored twice in a row, say so; its API settings in `companies.json` may be stale.
