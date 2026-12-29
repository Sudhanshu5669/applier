---
name: apply-run
description: Timed application run for this machine's person - apply to as many jobs, startup roles and placement drives that they can realistically get as fit in the time given (default 30 minutes), from the Sheet first and then outside it. Use when they say "apply run", "keep applying for N minutes", "apply to startups / placement drives", or "/apply-run [minutes]".
---

# Timed apply run (this machine's person only)

Argument: minutes (default 30), optionally followed by a focus ("startups", "drives", a city).

`/apply` covers Sheet rows. This run does those first and then keeps finding and applying until the
time is up. Everything in `.claude/skills/apply/SKILL.md` holds here (own name only, truthful
answers, resume check, no passwords or CAPTCHAs, record each job before the next).

## Start

1. Note the start time and the end time (`date`). Check it again every few applications and stop at the end.
2. Read `me/NOTES.md` (newest entries), `me/apply_answers.md`, the tail of `me/apply_log.md`,
   the person's rules (pay floors, experience and degree rules, roles they want) and
   `.claude/skills/apply/boards.md`.
3. `python3 scripts/build_resume.py --check` (Windows: `.venv/Scripts/python`). Upload nothing until it passes.
4. Open a new Chrome tab. Confirm the signed-in name on each site before applying there.

## Where to look, in order

1. **Sheet** Live and Backup: open rows that fit them without their name in `Applied by`.
   Priority companies (`team.toml`) first. Also add their name to any row the log shows they applied to.
2. **Placement drives and campus programmes** for their batch (off-campus, single registration,
   hiring hackathons: company career sites, Unstop, Superset links). Open the company's own page;
   aggregator listings are often closed. Log closed ones so they are not rechecked next run.
3. **Startups that hire directly**, one-click or short forms, where a fresher has a real chance:
   insiderOne (only when the 10-per-company 24 h caps have reopened: check the log's times),
   Internshala, Wellfound, Naukri, YC Work at a Startup (5 a week: spend on the best),
   LinkedIn Easy Apply (past 24 h, sorted by date), Ashby/Lever/Greenhouse startup boards.
4. New sources when those run dry; add what worked to `boards.md`.

"Could get placed" means: passes every eligibility line (batch, years, degree, city, pay floor),
role type they want, and at least the main stack overlaps their resume. Prefer fresh postings and
small teams over big-company reqs with thousands of applicants. Skip what the log already settled
(applied, closed, ineligible); check the site's own "Applied" state too.

## While running

- Don't stop to ask. The person may be away: hold anything that needs them (unknown answer, login,
  CAPTCHA, new account, assessment, video, a form that forbids AI or automation) in a list, with the
  link and the exact thing needed, and move on. Never guess an answer.
- Give a site at most a few minutes when it misbehaves, then move on.
- Append to `me/apply_log.md` after every submit or settled skip.

## Finish

1. Sheet: set `Applied by` / `Posting` / `Resume:` for any Sheet rows touched.
2. `me/NOTES.md`: a short entry (counts, where the next run should look, when caps reopen, what waits on them).
3. `HANDOFF.md`: counts and board findings only. `boards.md`: anything that saves time next run.
4. Report: how many applied and where, what was skipped and why in brief, and the held list with links.
   Give the real count; an application counts only if the site showed it was sent.
