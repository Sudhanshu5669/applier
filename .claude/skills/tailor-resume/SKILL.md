---
name: tailor-resume
description: Make a tailored one-page resume for a specific job, for the person on this machine only (me/). Use when someone asks for a resume for a company/role, or to fill in their missing Resume cells in the Sheet.
---

# Tailor a resume (this machine's person only)

Read `me/profile.toml`. Its `id` and `[person]` name are the only person you make resumes
for. If the request is for anyone else, stop and say they must run `/tailor-resume` on
their own machine. Never read or write another person's resume.

## Pick the jobs

- A named job: find it in the Sheet (or `data/state/jobs.json` / `data/manual_jobs.json`).
- "Fill my resumes": rows in Live/Backup where `Fits` includes this person's display name,
  `Posting` is Open, `Applied by` doesn't include them, and their `Resume:` cell is empty.
  Do the highest pay first; at most 6 per run unless asked for more.

## Make each one

1. Get the description: `python3 scripts/jd.py <Job ID>`; for manual jobs, WebFetch the link.
   Note the must-have skills, nice-to-haves, the domain, and the batch/eligibility line.
   If the person isn't eligible (wrong batch, needs 2+ years), say so and skip it.
2. Run `python3 scripts/build_resume.py --check`. If it fails, the person replaced `me/resume.pdf`
   by hand: read it, bring `me/resume.tex` up to it, and build `me/resume.tex --synced` first.
   Then copy `me/resume.tex` to `me/resumes/<company-id>-<short-role>.tex` (lowercase, hyphens).
3. Tailor, using only facts in `me/resume.tex` and `[resume].defendable_skills`:
   - Reorder Skills so the posting's must-haves come first; drop irrelevant items to make room.
     Never add a skill outside `defendable_skills`; never add anything in `never_claim`.
   - Reorder bullets and projects so the most relevant come first. You may reword a bullet to
     use the posting's terms for the same work (e.g. "distributed systems" vs "cluster"), but
     never change numbers, scope, team size, or what the person did.
   - Don't add a summary/objective section unless the posting asks for one.
   - Keep it to one page.
4. Build: `python3 scripts/build_resume.py me/resumes/<file>.tex`. Fix and rebuild if it fails
   or spills past one page. Render page 1 (`pdftoppm -png -r 70 -singlefile`) and look at it.
5. Show the person a short diff summary: what moved up, what was reworded, what was dropped.

## Put it in the Sheet

- If `[drive].local_sync_dir` is set (Google Drive for desktop), copy the PDF there, find it with
  Drive `search_files` by title, and write its `https://drive.google.com/file/d/<id>/view`
  link into this person's `Resume: <Name>` cell for that row.
- Otherwise write `ready: me/resumes/<file>.pdf` into that cell.
- Touch no other cell.
