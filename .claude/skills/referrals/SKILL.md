---
name: referrals
description: For open roles in the Sheet that fit this machine's person, search LinkedIn (in their own logged-in Chrome) for people working at that company, keep only those who publicly list an email on their own profile, draft a referral cold email for each from the person's resume, and record the contacts in the Sheet's "Referrals: <Name>" columns. Drafts only; never sends. Use when the person says "referrals", "find referrals", or "/referrals <Company> [role]".
---

# Referral contacts and cold-email drafts (this machine's person only)

Everything goes out under the name in `me/profile.toml`; drafts are written for that person only.
Claude never sends an email, a LinkedIn message or a connection request. The person sends.

## Rules (do not break)

- **Emails only from the contact's own profile:** the About section or Contact info, written there
  by that person. Never guess an address from a name pattern, never use an enrichment tool, never
  copy an email from a third-party site. No email on the profile: skip the person.
- **Caps, to protect the person's LinkedIn account:** at most 15 profiles opened per role and 60 per
  day (count them in `me/referrals/log.csv`), a few seconds between page loads, no parallel tabs.
- **Stop at once** on any LinkedIn "unusual activity", CAPTCHA, sign-in, or "commercial use limit"
  screen: leave the tab there and hand over (`AskUserQuestion`: "Done, carry on" / "Stop").
- Check the signed-in LinkedIn name is the person's before the first search.
- Facts in drafts come only from `me/` (resume, `apply_answers.md`, `profile.toml`); respect
  `never_claim`. Nothing the resume doesn't support.
- Never contact the same person twice: check `me/referrals/log.csv` first.

## Before the first role

0. Run `python3 scripts/build_resume.py --check` before attaching any resume to a draft. If it fails,
   sync `me/resume.tex` to the hand-replaced `me/resume.pdf`, rebuild with `--synced`, and
   re-tailor the variant you'll attach. Read the new PDF too: drafts should cite its newest points.
1. Read `me/profile.toml`, `me/apply_answers.md`, the resume variant for the role (the person's
   `Resume:` cell, else `me/resumes/<closest variant>.tex`), and `me/referrals/log.csv`
   (create it with the header `date,job_id,company,role,name,title,profile,email,status` if missing).
2. Read `linkedin.md` in this folder.
3. Load Claude in Chrome (one ToolSearch call) and work in one new tab.
4. `get_values` on `'Live'!A:Z` and `'Backup'!A:Z`; find columns by header name. The person's
   columns are `Referrals: <Name>` and `Referral status: <Name>` (add them at the end of the header
   row if missing, both tabs).

## Queue

`/referrals <Company> [role]` → that company's matching rows. Otherwise: rows where `Fits`
includes the person, `Posting` is Open and `Referral status: <Name>` is empty; same order as
`/apply` (pay tier, then Backup). Say in one line how many are queued and which come first.

If several roles at one company are queued, search once and reuse the contacts for each role
(one draft per role per contact is fine; one email per contact per company is better, naming
all the roles).

## Each role

1. **Search 1st-degree connections first (this is what finds emails).** LinkedIn shows a member's
   email in Contact info only to their 1st-degree connections, so:
   `https://www.linkedin.com/search/results/people/?keywords=<company>&network=%5B%22F%22%5D`.
   Keep only people who work there now: the card says `at <Company>` / `@<Company>` in the
   headline or a `Current: … at <Company>` line. Ignore `Past:` lines, `Skills:` matches (e.g.
   "Amazon Web Services") and student programs ("Amazon ML Summer School"). One search per
   company costs no profile views; do every queued company.
2. **Profiles.** For each current employee found, open the profile and click "Contact info"
   (the overlay isn't script-readable; zoom a screenshot). Take only the Email line, never phone,
   birthday or address. No email: record the person anyway as "no email shared" so the person can
   message them on LinkedIn.
3. **Company inbox (works well for startups).** Open the role's job page and the company's own
   careers / team / contact page in Chrome (it decodes Cloudflare-protected addresses) and collect
   `mailto:` links and addresses in the text. Keep hiring/careers/recruitment/hello inboxes the
   company publishes; skip support/marketing/sales ones. Never use people-search or "email finder"
   sites (weekday.works, RocketReach, ContactOut…): those are third-party compilations, not
   published by the person. Draft an application note (not a referral ask) for these.
4. **Only if no 1st-degree contact has an email:** a normal people search
   (`?keywords=<company> <role keyword> <city>`), opening ≤ 15 profiles and keeping only emails
   written in the About text. This rarely finds any (Rubrik pilot: 0 of 6).
5. **Draft** in `me/referrals/<company-slug>-<role-slug>.md`, one block per contact:
   - Subject: `Referral request: <Role> at <Company> (<req id>)`
   - ~120 words, plain and specific: greeting by first name; one line on why them (their team,
     stack or shared college, from their profile); who the person is (CS 2027, Chitkara, CGPA,
     current internship); one or two resume points that match the job description; the job link
     and req id; a direct ask to refer if they think it's a fit; note that the resume is attached;
     thanks; name, phone, LinkedIn.
   - Nothing invented; no flattery; no "I hope this email finds you well".
6. **Record.**
   - Sheet (re-read the row first; touch only these two cells):
     `Referrals: <Name>` = one line per contact `Name — Title — email — linkedin.com/in/<slug>`;
     `Referral status: <Name>` = `<n> profiles, <k> emails, <k> drafted (YYYY-MM-DD)` or
     `none found (<n> profiles, YYYY-MM-DD)`.
   - `me/referrals/log.csv`: one line per profile opened (status `email`, `no-email` or
     `skipped: <why>`), so the daily cap and the no-repeat rule can be checked.
   - Anything learned about LinkedIn's pages goes in `linkedin.md` (nothing personal).

When the person tells you they sent or got a reply, update `Referral status: <Name>` (`sent 2`,
`replied: <name>`) and the log.

## Finish

Report in 5 lines or fewer: roles done, contacts found, drafts written (file paths), roles with
none found, and profile views used today. Update `me/NOTES.md`; `HANDOFF.md` gets counts only.
Commit `linkedin.md` / this skill if they changed (never `me/`).
