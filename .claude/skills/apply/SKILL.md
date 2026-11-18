---
name: apply
description: Apply to the open roles in the Sheet that fit this machine's person and that they haven't applied to yet, filling each application in their own Chrome (Claude in Chrome) from me/. Asks for any missing detail and hands the tab over at logins, CAPTCHAs, codes and file pickers. Use when the person says "apply", "start applying" or "apply to my jobs".
---

# Apply to jobs (this machine's person only)

Every application goes out under the name in `me/profile.toml`. Apply only for that person;
if asked to apply for anyone else, refuse and say they should run `/apply` on their own machine.

## Before the first application

1. Read `me/NOTES.md` first. Its **Situation** section says why these applications matter to
   this person right now; keep it in mind for the whole run. Then read `me/profile.toml`,
   `me/resume.tex`, `me/apply_answers.md` (every answer they have given on a form) and
   `me/apply_log.md`. If `me/apply_answers.md` is missing, copy `templates/me/apply_answers.md`
   there and fill in what `me/profile.toml` already says.
2. Read `boards.md` in this folder: how each job board behaves and what works on it.
3. Load the Claude in Chrome skill (`chrome-browser` or `claude-in-chrome`, whichever is
   listed), then its tools in one ToolSearch call, including `form_input`, `file_upload`,
   `find` and `get_page_text`. Call `tabs_context_mcp`, open one new tab with
   `tabs_create_mcp`, and work in that tab for the whole run.
4. Read the `google-workspace` skill and `references/sheets.md`, then `get_values` on
   `'Live'!A:Z` and `'Backup'!A:Z` (sheet id in `team.toml`).

## The queue

- Rows where `Fits` includes the person's display name (their `[[members]]` block in
  `team.toml`), `Posting` is Open and `Applied by` doesn't include them. Find columns by
  header name.
- Leave out jobs `me/apply_log.md` already settled: applied, closed, ineligible, or skipped at
  the person's request (older entries name a row number or company + role, not a Job ID).
  Keep jobs that were only blocked (account wall, login, upload): the person helps with those now.
- Order: Live by `Pay` (₹35 LPA+, ₹20–35, ₹12–20, Not published), then Backup. Roles in the
  person's `last_choice_cities` go last. Read each row's `Notes` (e.g. "one active
  application at a time").
- Tell the person in one line how many roles are queued and which come first, then start.

## Each job

1. **Open the Link.** If the posting is gone (404, "no longer accepting", sent back to the job
   list), set its `Posting` cell to Closed (for a `manual:` Job ID also set `"status": "closed"`
   in `data/manual_jobs.json`), log it, and go to the next job.
2. **Eligibility.** Read the description (`python3 scripts/jd.py <Job ID>`, or the page).
   Skip only when the posting rules the person out: another graduating batch, more years than
   they have, a college list they're not on, a city they won't take, or a must-have they have
   none of. A weak fit is not a reason to skip. Not sure → ask. Log the reason.
3. **Resume.** First run `python3 scripts/build_resume.py --check`. If it fails, the person replaced
   `me/resume.pdf` by hand: read it, bring `me/resume.tex` up to it, rebuild with `--synced`, and
   re-tailor any `Resume:` file built before that. Upload nothing until the check passes.
   Use the file in the person's `Resume:` cell if there is one. Otherwise make a
   quick one with `/tailor-resume` steps 1–4 (reorder Skills and projects for this posting;
   skip the review summary) and fill the `Resume:` cell the way that skill says. If the build
   fails, use `me/resume.pdf`. Never upload anything from outside `me/`.
4. **Fill the form** from `me/apply_answers.md`, then `me/profile.toml` and the resume.
   - Every answer must be true. Never guess a number, date, address, yes/no or legal answer.
     If it isn't saved, ask the person (AskUserQuestion; batch this form's questions), then
     write the answer into `me/apply_answers.md` straight away, noting when it holds for one
     company only, so it's never asked twice.
   - Open questions ("Why us?", "Tell us about a project"): a few honest sentences from the
     resume and the posting, nothing the resume doesn't support. If the form asks for answers
     written without AI, leave those to the person.
   - Untick marketing emails, talent communities and "follow company". Tick the consent the
     site needs to process the application. Tick "everything above is true" only when it is.
   - Re-read every field before submitting: some boards rewrite fields after the resume
     upload (see `boards.md`).
5. **Submit.** Running `/apply` is the person's go-ahead to submit, so don't ask per job once
   every answer is settled. Wait for the confirmation page. If the site says they already
   applied, count it as applied.
6. **Record it before the next job:**
   - Sheet: re-read that row's `Applied by` and add the person's display name (names joined
     with ` + `, in the order of `people` in `team.toml`). Touch no other cell besides
     `Posting` (when closed) and the person's own `Resume:` cell.
   - `me/apply_log.md`: append
     `YYYY-MM-DD | <Job ID> | <Company> | <Role> | applied/closed/skipped/blocked | <resume file or reason>`.
   - Anything about the board that would help next time goes in `boards.md` (nothing personal).

## When you need the person

For a login, sign-up, password, CAPTCHA, email or SMS code, a file picker you can't fill, a
page that won't respond, or a fact about them you don't have:

1. Get the tab to the exact screen that needs them (the sign-in form, the CAPTCHA, the upload
   button) and leave it there. Don't navigate away or close it.
2. Take a screenshot to make sure that's what the tab shows.
3. Ask with AskUserQuestion ("Done, carry on" / "Skip this job"), saying in two lines which tab
   it is and exactly what to do there, e.g. "Mastercard tab, Workday sign-in: create an account
   with your email and a password, then pick Done." Send a `PushNotification` too if that tool
   is available.
4. When they answer, look at the screen again and carry on from where they left it.

Never type, make up or save a password; the person types it. A code they paste in chat may be
typed in. Before applying on any signed-in site (LinkedIn, Google, Naukri), check that the name
on the page is the person's; never apply through someone else's account.

## Keep going

Work through the whole queue unless the person says stop. Companies that cap applications
(see `boards.md` and `Notes`): ask which roles to spend the slots on. Record each job as you
go, so nothing is lost if the session ends.

## Finish

1. Commit and push `data/manual_jobs.json` and `boards.md` if they changed (never `me/`).
2. Report in 5 lines or fewer: applied (company, role), closed, skipped and why, and what's
   waiting on the person.
3. Update `me/NOTES.md` (where the queue stands) and `HANDOFF.md` (counts and board findings
   only, nothing personal).
