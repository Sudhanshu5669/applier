---
name: onboard
description: Set up a new person on this machine - interview them, fill me/profile.toml, convert their resume to LaTeX, add their search filters to team.toml and their Resume column to the shared Sheet. Use when someone new starts using Applier or says "set me up".
---

# Onboard the person on this machine

If `me/profile.toml` already has an `id`, this machine is set up for that person. Only
continue if they confirm they want to replace it (a machine serves one person).

1. **Their resume.** Ask for their resume PDF (or .tex). Read it fully.
2. **Grill them** with AskUserQuestion, a few questions per round. Ask, at minimum:
   - Internships, full-time, or both? Available from when? Graduation month/year?
   - Pay floor for the main list (LPA)? Want a Backup tier (₹6–12 LPA)? Funded startups?
   - Cities to exclude (or only these cities)?
   - Focus areas (backend, full-stack, GenAI, systems, data...)?
   - Which listed skills can they defend in a 30-minute technical round? (multiSelect;
     unticked ones go to `never_claim`.) Interview language?
   - Resume header location; phone number; full GitHub and LinkedIn URLs.
   - Anything on the resume that's wrong or outdated? Anything missing (projects, ratings,
     awards) they want added?
   - Whether to mention a PPO or a current offer.
3. **Write `me/profile.toml`** from `templates/me/profile.toml`.
4. **Write `me/resume.tex`**: start with `%%PREAMBLE%%`, then the body using the macros in
   `templates/resume/preamble.tex` (see an existing resume for structure). Transcribe the
   content faithfully; fix only typos and what they asked. Build it with
   `python3 scripts/build_resume.py me/resume.tex`, render it, and compare with their PDF.
5. **team.toml**: add a `[[members]]` block with their filters (no personal details).
   Commit and push it (never `me/`).
6. **Sheet**: insert a `Resume: <Name>` column before `Found on` in Live and Backup. Add their
   name to the `Applied by` dropdown options (each name alone, and combinations joined with
   ` + `). The sheet owner must share the Sheet with them (Drive `share_file`, writer).
7. Run `/scan-jobs` so roles that fit them get their name in `Fits`
   (rows already in the Sheet: update their `Fits` cell from `sheet_rows.py --all` output).
