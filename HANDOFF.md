# Handoff

Where the project stands, for the next session (yours, a teammate's, or the cloud watcher's).
Read this first; update it before you finish. Personal resume status lives in `me/NOTES.md`
on each person's machine, never here.

_Last updated: 2026-12-24 (evening Workday-only scan from a member's machine, see end); earlier 2026-12-23 (08:00 watcher run); earlier 2026-12-22 (18:00 watcher run); earlier 2026-12-21 (events.py now watches bharatcode.ai/hackathon: a priority digest entry each time its headline changes, i.e. a new Build League round); earlier 2026-12-18 (18:00 watcher run, see end); earlier 2026-12-14 (apply: 1 applied via a direct Barclays Workday link, role not in the Sheet; Barclays board notes + Playwright fallback in boards.md); earlier 2026-12-10 (18:00 watcher run, see end); earlier 2026-11-26 (18:00 watcher run, see end); earlier 2026-11-25 (apply on 5 links: all already applied, Onsurity set Closed; see end); earlier 2026-11-24 (18:00 watcher run, see end); earlier 2026-11-24 (08:00 watcher run: Workday sitemaps still hit 429, see end; Paytm added to Sudhanshu's priority companies); earlier 2026-11-23 (Sudhanshu: Workday 429s fixed with sitemap scanning in morning/evening halves, see end); earlier 2026-11-22 (Sudhanshu: apply 3 applied; priority companies Oracle/Samsung/Yamaha in the digest; Oracle board added; see end); earlier 2026-11-20 (18:00 watcher run, see end); earlier 2026-11-19 (Sudhanshu: apply 4 applied, 2 set Closed, 5 skipped; referrals 2 drafts; and 08:00 watcher run; see end); earlier 2026-11-11 (evening watcher run, see end; apply: Barclays Software Engineer JR-0000105230 via Workday, Barclays form notes in boards.md); earlier 2026-11-10 (Workday `extra_sites` added, Visa now scans Visa_Talent_Portal: 6 Live rows 277-282; new filter drops internships naming a past program year; apply: Visa ×2; referrals: Visa, 2 emails from posts); earlier 2026-11-07 (apply: Salesforce AMTS JR356580 via Workday, 1 applied; Salesforce Workday notes in boards.md; jobs.json had JR356580 closed since 17 Oct though it was live with an 8 Nov deadline, so the scanner may misread Salesforce postings as closed); earlier 2026-11-04 (evening watcher run, see end); earlier 2026-10-30 (apply: 6 applied, 2 closed, 1 waiting on sign-in; Cisco alert can be silenced, Google profile checks noted in boards.md; earlier 2026-10-28: apply: Stripe ×2 via Greenhouse embed, board notes added; referrals: IBM 1 role, 5 contacts with email (RocketReach, Abhinav's choice), 8 Gmail drafts; LinkedIn monthly search limit reached; earlier 2026-10-27: HTML email digest; title rules + email digest, see end; earlier, cloud watcher scan: 1 new on Live (Salesforce Software Engineering MTS, Hyderabad), 4 closed (Pure Storage MTS-Exa, Salesforce MTS Backend, HPE WLAN Engineer, TI Applications Engineer not in Sheet), 2 review-list roles rejected (Highradius SRE, Barclays Devops Engineer), 0 board errors; web_checks rotated for 8 companies: Apple and athenahealth postings gone, Cornerstone page blank, AryaXAI intern page unverified)._

## IDs

| Thing | Value |
|---|---|
| Sheet | "Applier Job Tracker", id `1YsLGpWP9mmmPZ0d5S4ekI-e3frRt91jM-i1iEKGBw0s` (owner: Sudhanshu's Drive), shared with Abhinav as editor |
| Repo | github.com/Sudhanshu5669/applier (private); Abhinav (SinghAbhinav04) invited with write access |
| Cloud watcher | Routine `trig_01XD73m1boqEmbghbQaovvVb` "Applier daily watcher", 8:00 and 18:00 IST (`30 2,12 * * *` UTC), Sonnet 5.5, environment Default `env_01V2GL7YGGnuFkKkZE5MzUQa`. Manage at claude.ai/code/routines |
| Old shortlist | claude.ai/artifact/9zLEkoXZUKWvCWm44fDq5T (superseded by the Sheet) |

## Status

Working:
- `scripts/scan.py` scans 192 of the 261 companies in `companies.json`: Workday 67, Greenhouse 55,
  SmartRecruiters 26, Lever 15, Ashby 14, Eightfold 5 (NetApp on the older v2 API), Oracle
  Recruiting Cloud 5 (JPMorgan, Amex, TI, Akamai, Icertis), and one each for Google (careers-page
  data, early-career filter), Atlassian, Rippling, AMD (Jibe) and Amazon. A full scan takes
  ~10–15 min; descriptions are cached in `verdicts.json`. Needs Python 3.11+ (`tomllib`): on
  Abhinav's Mac use `python3.11` (system `python3` is 3.9).
- Scan 2026-10-16 (late): 112 open scanned roles (85 fit Sudhanshu, 112 Abhinav) plus 87 hand-found.
  Hand decisions on the review list live in `data/state/reviewed.json` (212 so far: 18 ok,
  194 reject); the scanner honours them, so rejected roles stop coming back and ok ones close
  automatically. Filters added this session: `software_titles_only` on chipmakers and
  manufacturers (Micron, KLA, TI, NXP, Bosch…), batch years in titles, PhD/MBA/postdoc, bank
  operations titles, "Experience: N–M years" lines. A role that stops matching but is still
  posted keeps its Sheet row as is (fits emptied); only a role gone from the board is Closed.
- `sheet_rows.py` skips a scanned role when a hand-added row has the same link or company+title.
- Hand-found roles now list every member whose filters they pass (72 of Abhinav's roles also fit
  Sudhanshu; 4 of Sudhanshu's fit Abhinav).
- Still checked by hand (no readable API): D. E. Shaw, Uber, Flipkart and Navi (TurboHire),
  Walmart, PhonePe, Myntra, Zepto, Juspay, Media.net, Postman, Intuit (15 per page, all senior on
  16 Oct), Oracle, Apple, Synopsys, Quantbox (EU Greenhouse host doesn't resolve), Keka/Darwinbox
  startups, the IT services firms.
- Abhinav onboarded 2026-10-16: `[[members]]` block in `team.toml` (all India, intern + full-time,
  ₹12 LPA floor + Backup, startups). His own tracker was imported: 82 roles in
  `data/manual_jobs.json` (fits `abhinav`, note carries the reported pay), 69 companies in
  `companies.json` (23 with a board the scanner reads; the rest `ats: null`, checked by hand;
  Quantbox is on EU Greenhouse, which the scanner's API can't read).
- Sheet layout is finished (Google Sheets connector works locally and is attached to the routine).
  Tabs (after the late 2026-10-16 sync): Live (191 rows; 155 fit Sudhanshu), Backup (5:
  DiscoverDollar, IBM ×2, Magi, Ressl AI), Watch (154 companies), New finds (empty, Approve?
  dropdown), Changelog, Guide. `Resume: Abhinav` column exists; Fits refreshed for every row. Live and Backup have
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
   It is also the first cloud run with the new adapters: if its report lists errors for Google,
   JPMorgan/Amex/TI/Akamai/Icertis, NetApp, Rippling, AMD or Atlassian, the cloud environment's
   network allowlist needs www.google.com, *.oraclecloud.com, *.eightfold.ai, ats.rippling.com,
   careers.amd.com and www.atlassian.com.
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

0. `/apply` (added 2026-10-21, `.claude/skills/apply/`): applies in Claude in Chrome to the open rows that fit
   the machine's person and lack their name in Applied by. Fills forms from `me/apply_answers.md` (template in
   `templates/me/`), asks for anything missing and saves it, hands the tab over at logins, CAPTCHAs, codes and
   file pickers, then marks Applied by and logs to `me/apply_log.md`. Board behaviour is in `boards.md` there.
   First run 2026-10-21 (Sudhanshu): 8 applied, 1 closed, 3 skipped (experience/stack mismatch), 1 not found.
   Learned: Rippling ATS submit needs a human click (Cloudflare Turnstile); Cisco's own site works without
   Workday (careers.cisco.com/global/en/job/<req>) but pops an alert after each upload; Microsoft, Monotype,
   Franklin Templeton and Trellix needed sign-in/accounts made by the person. Details in `boards.md`.
   Browser auto-apply (Claude in Chrome) ran 2026-10-17 with the person logged in to Amazon and LinkedIn:
   Amazon, Akamai, Amex, TI, Cisco, Onsurity, Sony Research done; ~45 stale rows marked Closed in the Sheet.
   What's left is mostly behind account walls (Workday, Qualcomm/Microsoft), hidden file uploads (Google,
   AryaXAI) or needs a personal figure (Pramana CTC). Details in each person's `me/apply_log.md`.
   Workday: only Light & Wonder allows guest apply; every other tenant needs an account (Cisco, Mastercard, BlackRock, Equifax, HPE, Morningstar, PTC, Franklin, Monotype); CDK/JioStar/Philips/Red Hat/Semtech/Monotype trainee postings gone (Closed).
   Light & Wonder 79-81 submitted (Workday guest apply, no account; direct /apply/applyManually URL).
   Google: Search (148) and Cloud AI Engineer (66) submitted; cap is 3 per 30 days, SWE II roles skipped by choice.
   Sheet reconciled against the log 2026-10-17 (Applied by / Closed match; Resume cells filled where the file is known).

1. Check the 2026-10-16 morning watcher run (see "Not yet confirmed" above).
2. ~~Abhinav onboard~~: done 2026-10-16 (see Status).
3. ~~Review list~~: all 212 judged on 2026-10-16; new ones arrive per scan (watcher does 15 a run).
4. Set up the weekly `/discover` (a second routine, or run it by hand).
5. ~~Hyderabad~~: Sudhanshu's ban removed 2026-10-21 (`exclude_cities = []`, no `last_choice_cities`).
   Fits set to "Sudhanshu + Abhinav" on the 37 Hyderabad Live rows, and `sudhanshu` added to the 10
   Hyderabad roles in `data/manual_jobs.json`. Scans from now on include Sudhanshu for Hyderabad.
6. Possible adapters, by value: Uber (careers API moved; old `loadSearchJobsResults` is gone),
   TurboHire (Flipkart, Navi), Phenom (Thermo Fisher, athenahealth), Keka/Darwinbox startups.

## 2026-10-21 applying run (Abhinav)
- `data/manual_jobs.json` had lost the 2026-10-17 closures (they were never pushed). Re-applied: every
  hand-added role marked Closed in the Live tab is now `"status": "closed"` (56 changed, 59 closed in all).
- Live Applied by: 3 Qualcomm cells (rows 29, 30, 32) had gone back to `Sudhanshu` only; restored to
  `Sudhanshu + Abhinav`. Re-read before writing, never replace a name.
- Board notes added to `.claude/skills/apply/boards.md`: Workday `useMyLastApplication`, Barclays, PTC,
  Rippling (Cloudflare check), Cisco upload freeze, Rubrik.
- Barclays (16 roles from search.jobs.barclays, Pune/Bengaluru/Chennai/Gurugram) are not in the Sheet.
  Barclays isn't in `companies.json` yet; its board is Workday tenant `barclays.wd3`, site
  `External_Career_Site_Barclays`, so the scanner could read it.

## 2026-10-22: referrals
- New skill `/referrals` (`.claude/skills/referrals/`): finds people at a role's company on LinkedIn
  (person's own Chrome), keeps only those who list an email on their own profile, drafts referral
  emails into `me/referrals/` (private), never sends. Caps: 15 profiles per role, 60 per day.
- Live and Backup now have `Referrals: Abhinav` and `Referral status: Abhinav` (columns O, P).
  `sheet_rows.py` leaves unknown headers blank, so new scanner rows are unaffected. Sudhanshu can add
  his own pair by running `/referrals` on his machine (the skill adds missing headers).
- Citi Core Java Developer (Pune) added by hand (row 211); the other 22 Citi links needed 2+ years.
- 2026-10-23 first full `/referrals` run (54 companies): the method that works is searching the person's
  1st-degree connections per company; 6 current employees at 4 companies, 3 with an email. Plain
  people search finds ~no emails (LinkedIn hides them from non-connections). `scripts/referrals_daily.ps1`
  runs it headless for new rows; it is meant for a local Windows scheduled task (needs Chrome open).

## 2026-10-25 applying (Abhinav)
- New rows from the 10-23 scan (212-216): 4 applied (Qualcomm, Mastercard, Nasdaq, Cisco Cloud Engineer), 1 skipped (HPE).
- Board notes added for Mastercard and Nasdaq Workday, and Cisco step 1/2 quirks.
- 2026-10-26: 3 new rows (217-219) applied by Abhinav (Equifax SE I, TransUnion Associate Data Engineer x2).
  Referral tab: Abhinav's two templates filled, so his 121 drafts are complete.

## 2026-10-25 Referral tab (RocketReach)
- New Sheet tab "Referral" (sheetId 6): one row per contact, 1 HR + 10 engineers per person per company, names and LinkedIn links only (no emails). Drafts in K:L are formulas over templates in P:R. Done 2026-10-25: Swiggy, Amazon, Microsoft, Adobe, Salesforce, PayPal, Mastercard, Cisco, Zepto, Flipkart, PhonePe (22 rows each; Rubrik dropped by request). Zepto, Flipkart and PhonePe link to careers pages, not specific postings. Free RocketReach shows page 1 only (10 results per search), so vary job-title filters to get more.
- Abhinav must fill the [brackets] in his two templates (Referral!Q5:R6).

## 2026-10-25 /apply run (Sudhanshu's machine)
- Applied (7): Cisco x3 (2026386, 2026331, 2025418), Mastercard SWE I (R-294544), Rippling SWE I, HPE WLAN Engineer
  (1217772), Qualcomm Automotive Display SWE. Live `Applied by` now includes Sudhanshu on those rows
  (Rippling/Cisco/Mastercard/Qualcomm rows were Abhinav's, now `Sudhanshu + Abhinav`).
- Closed this run: Light & Wonder R322949 (Live 209), Citi Core Java (Live 211, also `closed` in
  `manual_jobs.json`), IBM x2 (Backup 3-4, also `closed` in `manual_jobs.json`).
- Blocked/skipped: Nasdaq R0027120 (Workday error + logout), Magi (Wellfound account), Bosch CRM (Dynamics skills).
- Board notes (Cisco extra questions, Mastercard/Nasdaq Workday, HPE, Qualcomm, IBM/Citi closed pages) are in
  `.claude/skills/apply/boards.md`.

## 2026-10-26 (Sudhanshu's machine)
- Reviewed referral targets: the Referral tab's roles were mostly SDE I / 1+ yr postings. Early-career shortlist (2027 grad, intern, 0-yr) recorded in the chat only; new targets to be built into the tab.
- Applied: Graviton Software Engineer (2027 Graduate) (Live row 3). Its Posting was wrongly `Closed`; set to Open after a successful submit. Greenhouse note: School list lacks Chitkara (use "Other"), degree "B.Tech".
- Referrals: Graviton has 10 current engineers on LinkedIn (all 3rd+, no emails).
- Referral tab (sheetId 6) rows 244-253: 10 Graviton engineers for Sudhanshu (LinkedIn only, no emails; status 'To email').
- Applied: HackerRank SDE Intern (Live row 21). Referral tab rows 254-262: 9 HackerRank engineers for Sudhanshu (HackerRank's people page works better than keyword search).

## 2026-10-27: title rules and email digest
- Per-member title rules: `title_require` / `title_exclude` in `team.toml` (checked in `filters.classify`).
  Sudhanshu now gets SDE-type titles only (SDE, aSDE, SDE-1, SDE intern, software engineer/developer, MTS,
  backend/full-stack/AI engineer); no cloud, DevOps/SRE, hardware/embedded, data/BI, security, CRM or research.
  Abhinav's filters are unchanged. Of Sudhanshu's 111 open fits on 27 Oct, 67 pass. Existing Sheet rows keep
  their old Fits until refreshed. Global non-tech rule `talent` narrowed to recruiting titles (Amazon SDE intern
  "University Talent Acquisition" and UBS "Graduate Talent Program" were being dropped).
- `scripts/digest.py`: per-member email of open roles not yet applied (Sheet Applied by) or emailed
  (`data/state/emailed.json`), focus matches first (`prefer`), with a referral nudge. The watcher sends it via
  Gmail (scan-jobs step 6). Recipient address lives only in the routine prompt.
- Gmail connector is attached to the routine: the 18:00 IST run on 27 Oct sent the first digest (19 roles).
- Digest is now an HTML email (`html` in `digest.json`, sent as Gmail `htmlBody`, plain-text `body` kept as the
  fallback): role cards with a pay pill coloured by tier, type, short location, posted/found age, an Apply button
  and a LinkedIn "People you know there" link (1st + 2nd connections at the company); subject names the top-paying
  companies. Capped at 70 roles per email (`MAX_ROLES`) to stay under Gmail's ~100 KB clipping; the rest go in
  the next one. A 6-role preview was mailed to Sudhanshu on 27 Oct. The routine prompt (step 4) was
  updated the same day to send `htmlBody` + plain-text `body`; first HTML run is 28 Oct 08:00 IST.

## 2026-10-27 (18:00 IST watcher run)
- Scan: 3 new (KLA Full Stack added to Live row 222; Salesforce MTS Backend and Monotype Research Engineer already in Sheet), 4 closed (already Closed in Sheet), 0 board errors. Razorpay AI Builder rejected. web_checks rotated for 8 companies (all manual postings consistent; Zycus AI Intern still open). First digest sent via Gmail (19 roles to Sudhanshu).

## 2026-10-28 (08:00 IST watcher run)
- Scan: 2 new (Cisco Software Engineer, Rippling SWE I FullStack; Live rows 223-224), 3 Qualcomm rows set Closed, 0 board errors. Elastic AI Tool Admin, ServiceNow SE (2-5 yrs), Ubisoft R&D (C++), Arista SE (5+ yrs) rejected. web_checks rotated for 7 companies (PowerSchool, Global Payments already Closed; UBS/Walmart pages list nothing; D. E. Shaw only senior roles).
- First HTML digest sent via Gmail (3 roles to Sudhanshu). Note: Google-Sheets update_values takes no value-input-option parameter in this connector (omit it).

## 2026-10-28 (18:00 IST watcher run)
- Scan: 1 new on Live (Google Data and AI Engineer, row 225; Stripe/Salesforce/Rippling Data Infra/Equifax already in Sheet), 4 set Closed (Google Search, Morningstar, Rippling SWE I, Monotype Research Engineer), 0 board errors. Commvault, GitLab, AMD, Ubisoft rejected. web_checks rotated for Uber, Sapient Priors, Nutanix, IBM (pages give nothing readable). Digest: 5 roles emailed to Sudhanshu.
- Note: running `scan.py` twice in a run makes the second run's "new/closed" empty (state already updated); sheet_rows works from jobs.json so it is still correct.

## 2026-10-28 (Sudhanshu's machine)
- Removed Graviton Research Capital from `data/companies.json` (now 261 companies; the scanner no longer reads its
  Greenhouse board). Its Live row (applied) and Referral tab rows are kept as they are. Its job
  `gh:gravitonresearchcapital:8764240002` stays `open` in `jobs.json` because the scanner only closes jobs of companies it scans.
- Nielsen was asked to be added; it was already tracked (tier 0, SmartRecruiters `TheNielsenCompany`), no change.

## 2026-10-29: inbox tracking, prep notes, hackathons and news (Sudhanshu's machine)
- `scripts/inbox.py`: the watcher reads hiring mail in the inbox of the member whose Gmail is attached
  (`track_inbox = true`; only Sudhanshu, the routine's Gmail is his). Searches are built from
  `data/email_senders.json` (job boards and test platforms; company domains from `companies.json`
  careers hosts or an `email_domains` list; companies applied to, by name in the subject), with personal
  mail providers excluded in every query and again in `triage`. State in `data/state/inbox.json`: threads
  handled, and one entry per hiring email (company, role, Job ID, stage, due date, short note), never email
  text or links. Stages fold per application into a `Status: <Name>` column on Live and Backup (added by
  the watcher; `inbox.py column` gives the values, null cells are skipped).
- Gmail notes: search results carry no date (`id_date` reads it from the message id); one thread can hold
  many applications (Amazon), so stages are kept per message; read with MINIMAL (snippets) first,
  PLAIN_TEXT only when needed (a 12-message Amazon thread is ~200 KB as PLAIN_TEXT).
- Backfill run locally on 29 Oct over the last 30 days: 77 threads, 73 entries, statuses for 41 Job IDs.
  Nothing is marked emailed yet, so the next digest carries all of it once.
- `scripts/events.py`: open hackathons from lablab.ai (page's embedded event list), Devpost API, Devfolio
  search API and Unstop public API, online or in India, 15 per source; `events_seen.json` stops repeats.
  MLH redirects to mlh.com and isn't read. The watcher picks ≤6 and adds ≤4 news items from WebSearch,
  morning run only (`events = true`).
- Prep notes: for each OA/interview still ahead (`inbox.py prep`), the watcher researches the format and
  writes a card into the digest (once per email).
- `digest.py --extras extras.json`: new sections "Coming up" (red, OAs/interviews soonest first; ≤48 h
  flagged in the subject), application updates (one line per application at its furthest stage;
  rejections and confirmations as counts), prep cards, hackathons, news. Sends when anything is new
  (`send` in digest.json, not `ids`). `--sent` also marks inbox entries, prep notes and events.
- Routine prompt updated the same day (Gmail is Sudhanshu's mailbox; search only with inbox.py's queries;
  hackathons/news in the 08:00 IST run only). scan-jobs SKILL steps 6-9 describe the flow.
- IBM is now scanned (`ats: {"type": "ibm"}`, adapter in `scripts/applier/ats.py`): IBM's careers search API
  (www-api.ibm.com/search/api/v2, POST, filters `field_keyword_05` = country, `field_keyword_18` = level). Only
  India roles IBM tags "Entry Level" or "Internship" are read; job pages are behind an AWS WAF bot check, so
  descriptions can't be read to judge "Professional" roles (1,151 of 1,153 India roles on 29 Oct). On 29 Oct the
  two entry-level roles were a quality analyst and an executive-referral requisition: nothing matched.

## 2026-10-29 (08:00 IST watcher run)
- Scan: 0 new, 1 closed (Salesforce Software Engineering MTS, already Closed in Sheet), 1 board error (Qualcomm HTTP 429, rate limit). No Sheet rows needed. Review list empty; web_checks not rotated this run.
- Inbox: 4 threads, all already handled. Added `Status: Sudhanshu` column (Live col S) from `inbox.py column` (41 statuses). Prep note: Isocode Labs OA (format unpublished). Digest sent (1 coming up, 3 hackathons, 1 news).
- Note: `inbox.py triage`/`column` take the file before the options (`triage FILE --member ...`).

## 2026-10-29 (18:00 IST watcher run)
- Scan: 3 new on Live (Cisco Software Engineer x2, Qualcomm Engineer- Camera; rows 226-229 with Microsoft Software Engineering approved from the review list), 2 TransUnion Associate Data Engineer set Closed (rows 218-219), 0 board errors. Commvault Software Engineer (Python) rejected.
- Inbox: 2 updates (HackerRank SDE Intern interview invite, AI voice take-home, no date; Light & Wonder BI Developer rejected). Status cells S21, S82 updated. Prep note: HackerRank. Digest sent (2 roles). Hackathons/news skipped (evening run); web_checks not rotated.
- Note: `scan.py --only X` still ran a long time (~10+ min) in the cloud; avoid it, edit reviewed.json and use sheet_rows.py instead.

## 2026-10-30 (08:00 IST watcher run)
- Scan: 2 new (Google Software Engineer, Full Stack added to Live row 230; TransUnion Associate Data Engineer already Closed), 1 closed (Monotype Research Engineer, Live row 90 set Closed), 0 board errors. Atlassian Data Platform Engineer rejected (3+ yrs). web_checks: Intuit and Media.net (nothing listed); Arcesium (HTTP 429) and MakeMyTrip (503) not checked.
- Inbox: 1 update (HackerRank SDE Intern test done). Fixed Status cells: Light & Wonder BI Developer is row 81 (Rejected 29 Oct); row 82 had been wrongly marked and is cleared. Digest sent (2 roles, 6 hackathons, 1 news).
- Note: sheet_rows.py `closed_ids` lists every closed job ever; compare with the Sheet's Posting column and include Backup job ids in `--existing`. The checkout may be a detached HEAD; push with `git push origin HEAD:main`.

## 2026-10-30 (18:00 IST watcher run)
- Scan: 6 new (Live rows 231-236: Cisco SE x2, Google SWE Full Stack, PTC Associate Software Analyst, Philips Data Science/AI Intern, Qualcomm WLAN Firmware; Rubrik and Salesforce already in Sheet), 3 set Closed (Tower AI/ML intern row 8, Pure Storage MTS-Exa row 105, PTC JR112163 row 181), 0 board errors. Cisco 2026640 approved; Cisco 2027017 (5+ yrs), Plane DevOps, NXP Data Engineer rejected.
- Inbox: 5 threads, all already handled, no updates. No prep notes. Digest sent (2 roles). Hackathons/news skipped (evening run).
- web_checks: IQVIA (410 gone), Myntra (maintenance page), PhonePe, Eternal (no listings readable) rotated; Arcesium (429), MakeMyTrip (timeout), Oracle (403) not checked.

## 2026-10-31 (Sudhanshu's machine)
- Applied: Microsoft Software Engineering (Live 228; Applied by now Sudhanshu + Abhinav). Board note: Microsoft's resume upload re-parses and overwrites contact fields (see boards.md).

## 2026-10-31 (08:00 IST watcher run)
- Scan: 4 new (PayPal Backend (Java) and iOS added to Live rows 237-238; PayPal Data Engineer is Abhinav-only; Rippling SWE I FullStack reappeared, Live row 224 set back to Open), 3 closed (PTC Associate Software Analyst row 234 and Philips Data Science/AI Intern row 235 set Closed; Salesforce MTS Backend already Closed), 0 board errors, review list empty. Qualcomm WLAN Firmware (row 236) was already in the Sheet.
- Inbox: Microsoft Software Engineering application confirmed (Live S228 = Applied 31 Oct); two HackerRank Orchestrate marketing mails ignored. No prep notes. Digest sent (3 roles, 6 hackathons, 2 news). web_checks not rotated.
## 2026-10-31 sweep and /apply run
- Full scan: 193 boards, 85 matching open roles, 4 new (PayPal x3, Rippling FullStack), 3 closed. 68 companies have no scanned board; career pages checked by hand, mostly dead or JS-only.
- Entry-level roles checked against JDs: most fail on years or tier-college rules. Applied outside the Sheet: Pramana, iRage, Quantbox, SingleStore. Hevo x2 and ION were already applied on Oct 15-16.
- Leads not yet checked: Flipkart (turbohire), Navi (turbohire), CarDekho (darwinbox), Synopsys software-engineering list, Nutanix India full list, PhonePe openings, Amazon SDE I.

## 2026-10-31 Experience filter: four bugs found and fixed (Sudhanshu's machine)
Prompted by the digest being full of roles that want 1-4 years. The scans were never the
problem: they finish twice a day, 0 board errors, and descriptions are read (1082 cached
verdicts, none empty, 683 rejected on years). The filter and the digest order were wrong.

1. **A fresher phrase anywhere beat a stated minimum.** `_FRESH` was checked before the years
   figure, so an ad asking for 4+ years was accepted whole because an EEO or culture line said
   "entry-level" or "we also hire recent graduates". This contradicted the rule in CLAUDE.md
   ("largest stated minimum years wins"). Now the minimum is computed first; a real minimum of
   2+ years rejects, and fresher wording alongside it makes the role `unclear` (review list)
   rather than an accept or a silent drop.
2. **Years written as words or months were invisible.** "a minimum of three years" and
   "18 months of industry experience" both read as "no experience level stated" and were
   accepted blind. Added `_YEARS_WORD` and `_MONTHS`.
3. **"Preferred" anywhere made a hard minimum look waivable.** Job ads carry a "Preferred
   qualifications" heading far from the hard minimum in "Basic qualifications", so a global
   check softened nearly every Amazon ad. Softening now only counts within `_NEAR` (120 chars)
   of the figure, and `_NEVER_SOFT` ("non-internship", "post-graduation") blocks it outright.
   Amazon's "SDE, Alexa For Shopping" (3+ years non-internship) correctly rejects again, which
   matches the hand decision to skip it on 2026-10-21.
4. **A ceiling read as a minimum.** Stripe's new-grad ad says candidates "should have no more
   than 18 months of professional experience"; that parsed as a 2-year minimum and would have
   demoted a genuine new-grad role. `_CEILING` now skips upper limits ("no more than", "at
   most", "up to", "fewer than").

`minimums(text)` is the new helper returning (years, waivable) pairs; `experience_verdict`
keeps its ("ok" | "reject" | "unclear", reason) contract, so `verdicts.json` entries stay
2-element lists.

**Digest order (`scripts/digest.py`).** It sorted by pay tier alone, so tier-3 "SDE I, 1 year"
roles led every email and real entry-level postings were pushed past `MAX_ROLES`. New key:
`entry_grade` first, then interns, then the member's `prefer` focus, then pay. Sections are now
"Entry level and interns" / "Asks for about a year" / "Level not stated".

`entry_grade(why, title, kind, grad_year)` in `filters.py` grades a matched role 0/1/2. The
title wins when it names the level: "Interim Engineering Intern_2027_SW" and "2027 Campus
Hire_Engineer_SW" give no years in their descriptions, so they used to be graded "level not
stated" and sank to the bottom of the digest. `STRONG_ENTRY` deliberately excludes "SDE I",
"Engineer I" and "Associate", which big companies use for roles screening for a year of work.

**State.** All 97 open postings on readable boards were re-judged against the fixed rules
(descriptions refetched; `data/state/verdicts.json` rewritten). 302 stale accept/unclear cache
entries for postings not currently open were dropped, so **the next scan will refetch those
descriptions and run longer than usual**. The 683 year-based rejects were kept as they are; a
full re-judge of those is optional cleanup, and would only ever add candidates back.

Result for Sudhanshu's 57 open fits: 22 genuinely entry level (8 of them interns), 27 that want
about a year, 8 with nothing stated. Those 27 were what the digest used to lead with.

Note: `scan.py` and `digest.py` need Python 3.11+ for `tomllib`; this Windows machine has 3.10,
so neither runs locally here. Only the cloud watcher runs them. Verified instead with
`py_compile` plus a standalone re-judge and a digest-order preview.

## 2026-10-31 Referrals: low-follower targeting (method note)
A second HackerRank pass asked for employees with a small following, on the theory that the
3K-48K-follower people get far more referral requests. Worth reusing for other companies.

- The company People page (`/company/<slug>/people/`) takes a "Where they live" facet (India sets
  ?facetGeoRegion=102713980) and a keyword box, and its cards print follower counts for SOME
  people. A card with no count does NOT mean a small following (Stripe 2026-10-31: two such cards had 16,722 and 15,123 followers), so a real follower filter still needs the profile opened. "Show more results" clicked 3 times by
  script loaded 48 of 193 matches.
- On a profile, the person's own follower count is the **first** "N followers" in the page text;
  later ones belong to companies in the sidebar. Wait ~6 s after navigating, or the count reads
  as absent. A profile showing no count displays only "500+ connections".
- The default People list is "associated members", not employees: it mixes in Campus Crew
  students, badge holders ("5-star SQL") and ex-employees, so filter headlines for a segment
  naming the company that is not prefixed Ex-/Former.
- Result for HackerRank: 8 profiles opened (cap is 15 per role), 5 contacts kept, 2 with a
  confirmed count under 1000, 1 with an email already found by the 2026-10-30 GitHub-org pass.
  Details and drafts stay in the person's own `me/`.

These notes are in `.claude/skills/referrals/linkedin.md`.

## 2026-10-31 Resume pipeline can go stale silently
If someone updates their resume PDF outside the repo, `me/resume.tex` keeps its old content and
every file `/tailor-resume` produces inherits it, with nothing warning that the generated resume
is older than the PDF being attached by hand. Found on this machine: the base .tex was 11 days
behind the PDF, and all 22 tailored .tex files were missing a bullet the PDF had.

Worth adding to `/tailor-resume`: compare the mtime (and ideally the extracted text) of
`me/resume.pdf` against `me/resume.tex` and stop if the PDF is newer. No personal content here;
details are in each person's own `me/NOTES.md`.

## 2026-10-31 (18:00 IST watcher run)
- Scan: 0 new, 0 closed, 0 board errors. Review list (Amazon Alexa for Shopping 3+ yrs, Jump HPC 5+ yrs, State Street Cloud Platform 10+ yrs) all rejected. No Sheet changes needed; Status column unchanged.
- Inbox: HackerRank SDE Intern and SingleStore application confirmations recorded (SingleStore not in Sheet). Digest sent (2 coming up, 2 confirmations). Hackathons/news skipped (evening run); web_checks not rotated.
- Fixed `scripts/digest.py`: `top` was undefined (NameError, from the 2026-10-31 reorder); now the roles matching the member's `prefer` focus.

## 2026-10-31 /apply guard: the apply log can disagree with the Sheet and the inbox
A `/apply` run on a Stripe URL turned out to be a role applied to two weeks earlier. Three
records disagreed: the Sheet said applied, the inbox had the confirmation, and `me/apply_log.md`
had no Stripe entry at all, so the log (which `/apply` reads to skip settled jobs) would not have
stopped a duplicate submission.

- Worth checking the Sheet's `Applied by` and the member's inbox state, not just the apply log,
  before opening a form. The inbox confirmation is the strongest evidence: it comes from the
  employer.
- A confirmation email recorded with `job_id: null` hides which role it was for. Stripe's
  28 Oct mail was stored as a generic "Stripe application"; the subject line named the role.
  Worth having `inbox.py` keep the role from the body when the job id can't be matched.
- Gap found: Stripe's "Software Engineer, New Grad" (gh:stripe:8130876) is open in jobs.json and
  matches a member, but has no row in Live or Backup. Since it is no longer "new", a scan will
  not add it. Other applied-but-unrowed jobs may exist; a sheet_rows reconciliation pass against
  open jobs would find them.

## 2026-10-31 /apply run (Abhinav's machine)
- Applied 13 (10 Live incl. Graviton, PayPal x2, Cisco x2, Qualcomm, Rippling FullStack, KLA; Backup: Bosch,
  DiscoverDollar, Magi). Live row 224 (Rippling SWE I FullStack) is live again although it 404'd on 30 Oct.
- Board notes added in `.claude/skills/apply/boards.md`: PayPal modal/screenshot stall, Rippling LinkedIn
  truncation, KLA Workday prompts, SmartRecruiters oneclick-ui shadow DOM (Bosch), Keka CAPTCHA (DiscoverDollar), Wellfound.
- Referral method that worked without LinkedIn: RocketReach free name search, then GitHub user search in Chrome
  (`github.com/search?type=users&q=<company> location:<city>`; the web UI isn't API-rate-limited) and each user's
  own README (`raw.githubusercontent.com/<login>/<login>/main/README.md`) for an email they publish.

## 2026-11-01 (08:00 IST watcher run)
- Scan: 0 new, 0 closed, 0 board errors, review list empty. No new Live/Backup rows.
- Inbox: HackerRank SDE Intern got an AI recruiter-screen invite (Live S21 = "Interview invite 1 Nov"); other threads already handled. Prep note written. Digest sent (1 coming up, 5 hackathons, 2 news).
- web_checks: Juspay, Urban Company, Postman (nothing listed); Arcesium (429), Navi/Oracle (403), MakeMyTrip (timeout) not checked.

## 2026-11-01 (Workday pagination fix)
- Bug: `ats.workday()` read `total` from every page, but Workday sends it on page one only (0 after), so every Workday
  board stopped at 2 pages = 40 postings. 30 of 67 Workday boards were capped (Mastercard 233 India postings, Citi 933,
  HPE 408, Target, Deutsche Bank, Nvidia, Salesforce, Visa, Morgan Stanley, Wells Fargo...). Fixed in `ats.py` (commit 4f91f8e).
- Expect the next watcher run to report a burst of new roles (dry-run found 9 new, 77 to review by hand, mostly HPE, Citi,
  Nvidia) and not a normal day's count. Work the review list as usual; Mastercard still has no entry-level India title
  (only "Software Engineer II", which `classify` treats as senior).

## 2026-11-01 /apply run (Sudhanshu's machine)
- Applied: TransUnion Associate Developer (Workday req 19042914, Bengaluru; `wd:transunion:19042914`). It was not in Live or
  Backup and not in `jobs.json` when applied (posted ~30 Oct), so there is no Sheet row to mark; the next scan may add one
  with an empty Applied by.
- Board note for TransUnion's questionnaire added to `.claude/skills/apply/boards.md` (nationality list needs a scrolled click; script
  option lookup failed on Questions 2, real clicks worked).

- 2026-11-01 referrals: TransUnion Associate Developer, 5 profiles opened, 0 emails, 5 LinkedIn drafts (no Sheet row to update).
  Company People page `?facetGeoRegion=102713980&keywords=software%20engineer` worked again; a navigation briefly bounced via
  linkedin.com/ (looked like a logout, was not).
- 2026-11-01 /apply (Sudhanshu): Magi Engineering Intern applied via Wellfound (Backup row 5, Applied by set). Wellfound onboarding notes in boards.md;
  its Pune intern search lists ~72 jobs, an unscanned source.
- 2026-11-01 /apply (Sudhanshu): Intuit Software Engineer 1 (Bangalore, Avature) applied from a link he supplied; not in the Sheet. Avature form notes in boards.md.

## 2026-11-01 (18:00 IST watcher run)
- Scan (first after the Workday pagination fix): 9 new on Live (rows 239-247: Applied Materials Python Cloud Developer, Citi Mainframe C10, HPE Cloud Developer / Software Systems Engineer-Devops / Systems-Software Engineer I, Intel Software Application Development Engineer, JioStar intern, TransUnion Associate Developer, eBay MTS 1 Backend), 1 closed (Rubrik Cloud: Azure, row 5), 0 board errors. 80 on the review list, 15 judged (14 reject, HPE Fullstack Developer 1210369 ok; it enters the Sheet on the next scan). 65 review roles still unjudged (HPE, Citi, NVIDIA, Deutsche Bank, Intel...).
- TransUnion Associate Developer (row 247): Sudhanshu applied on 1 Nov outside the Sheet; Applied by left empty (belongs to the people), so the digest listed it.
- Inbox: 5 application confirmations (Intuit SE1, Wellfound: Magi, AITAINMENT, Timbre, Runmivo), no tests or interviews. Fixed None-role crash in `inbox.py`/`digest.py` for confirmations without a role. Backup has no Status column. Digest sent (4 roles). Hackathons/news skipped (evening run).
- web_checks: Synopsys, Zepto, UKG (nothing readable).

## 2026-11-02 (08:00 IST watcher run)
- Scan: 1 new (HPE Fullstack Developer, Live row 248), Cisco IT Software Engineer (row 161) set Closed, 1 board error on the rescan (Microsoft HTTP 429; first scan clean). 15 review-list roles rejected (HPE x5, Citi x4, eBay, Intel, NVIDIA, Applied Materials, Deutsche Bank); 51 still unjudged (mostly HPE embedded/firmware, NVIDIA, Citi).
- Inbox: HackerRank SDE Intern AI screen completed (1 Nov); Status cell S21 left as "Interview invite 1 Nov". No prep notes. Digest sent (1 role, 5 hackathons, 2 news). web_checks not rotated.

## 2026-11-02 (18:00 IST watcher run)
- Scan: 6 new (Cisco SE x2, Google SWE Security/Privacy/Detection (Abhinav only), Philips Software Technologist I added to Live rows 249-252; Rubrik Cloud: Azure row 5 set back to Open; Microsoft SE already in Sheet), Qualcomm Camera Firmware (row 109) and Google SWE Full Stack (rows 230, 233) set Closed, 0 board errors. 15 review-list roles rejected (NVIDIA x3, Cadence, Deutsche Bank, HPE x10); 38 still unjudged (HPE embedded/firmware, NVIDIA, Intel, Deutsche Bank...).
- Inbox: 12 threads, all already handled, no updates; no prep notes. Digest sent (3 roles, 2 coming up). Hackathons/news skipped (evening run); web_checks not rotated.

## 2026-11-03 (08:00 IST watcher run)
- Scan: 3 new (Enterpret ML Intern (Abhinav only), PayPal Software Engineer Android, Rippling Software Engineer-1; Live rows 253-255), HPE WLAN Engineer (row 203) and TransUnion Associate Developer (row 246) set Closed, 0 board errors on the first scan (1 on the rescan). 15 review-list roles rejected (AMD, HPE x5, Citi, State Street, Philips, Deutsche Bank x4, Intel, NVIDIA-style hardware); 24 still unjudged (HPE embedded/firmware, NVIDIA, Intel, JioStar, S&P, NXP...).
- Inbox: 12 threads, all already handled, no updates; no prep notes. Digest sent (3 roles, 2 coming up, 5 hackathons, 2 news). web_checks not rotated.

## 2026-11-03 (18:00 IST watcher run)
- Scan: 7 new (Live rows 256-259: Intel GPU Logic Design (Abhinav only), Philips Apprentice Trainee (Software Developer L1), Pure Storage MTS-Exa, Razorpay Frontend Engineer; Backup row 8: IBM Software Developer; AlphaGrep C++ Developer and Rubrik Winter Intern were already in the Sheet), Cisco SE (row 223) and Philips Software Technologist I (row 252) set Closed, 1 board error (Mastercard HTTP 429). 14 review-list roles rejected (ServiceNow SE 4+ yrs, LSEG, eBay, HP, Autodesk, DB, HPE x4, Micron, NVIDIA, Intel x2); ~17 still unjudged (HPE, JioStar, S&P, NXP, BlackRock, State Street...).
- Inbox: 14 threads, only 2 new (HackerRank Orchestrate marketing, ignored); no status changes. No prep notes. Digest sent (4 roles, 2 coming up). Hackathons/news skipped (evening run); web_checks not rotated.

## 2026-11-04 (08:00 IST watcher run)
- Scan: 1 new (Qualcomm Engineer, Associate, Abhinav only; Live row 260), PayPal Backend (Java) and iOS (rows 237-238), Philips Apprentice Trainee (row 257) and IBM Software Developer (Backup row 8) set Closed, 1 board error (Microsoft HTTP 429). 15 review-list roles rejected (HPE, JioStar, S&P, LSEG, TransUnion DevOps, ADI, NXP, DB, State Street); BlackRock AI Data Scientist left unjudged.
- Inbox: 11 threads, all already handled, no updates; no prep notes. Digest sent (2 coming up, 3 hackathons, 2 news). web_checks not rotated.
- The checkout was a detached HEAD; push with `git push origin HEAD:main`.

## 2026-11-04 (18:00 IST watcher run)
- Scan: 4 new on the first scan (Live rows 261-262: Fidelity Associate Systems Engineer and Qualcomm Associate Engineer, both Abhinav only; IBM Associate system Engineer (Kolkata, Abhinav) and Salesforce MTS Backend were already in the Sheet), Sprinto AI Implementation Intern (row 128), Razorpay Frontend Engineer (259) and Qualcomm Engineer, Associate (260) set Closed; Rubrik Winter Intern (4), AlphaGrep C++ Developer (142), Salesforce MTS Backend (206) set back to Open. 0 board errors. 15 review-list roles judged: Microsoft Software Engineer ok (fits Sudhanshu + Abhinav, already in Sheet), 14 rejected (Intel, Target, Deutsche Bank x2, Pure Storage x2, TI, Bosch x3, TransUnion, Applied Materials 2-4 yrs, State Street, Citi); review list now empty.
- Inbox: 1 update (HackerRank SDE Intern: new Chakra voice take-home interview invite, 40 min, no date; Live S21 = "Interview invite 4 Nov"), 2 HackerRank Orchestrate mails ignored. Prep note written from the invite itself (no web research). Digest sent (Microsoft role, 2 coming up, 1 prep). Hackathons/news skipped (evening run).
- web_checks: CarDekho (careers page lists no roles; Darwinbox portal not readable) and ZS (nothing listed) rotated; Arcesium (429), MakeMyTrip (timeout), Navi (403) not checked.
- The checkout was a detached HEAD; push with `git push origin HEAD:main`.

## 2026-11-05 (08:00 IST watcher run)
- Scan: 1 new (Philips Software Technologist I, already in Sheet; row 252 set back to Open), PayPal Software Engineer Android (row 254) and Fidelity Associate Systems Engineer (row 261) set Closed, IBM Associate system Engineer gone (no Live row), 1 board error (Microsoft HTTP 429). Citi Full Stack Developer AVP rejected; review list empty.
- Inbox: 9 threads, all already handled, no updates; no prep notes. Digest sent (1 coming up, 3 hackathons, 1 news). web_checks not rotated.
- The checkout was a detached HEAD; push with `git push origin HEAD:main`.

## 2026-11-05 (18:00 IST watcher run)
- Scan: 7 new on the first scan (Live rows 263-268: NXP Instructional Design & Training Developer, Qualcomm Associate Engineer - RF SW, State Street Technology Early Career Entry Program (Abhinav only), Swiggy Software Dev Engineer I, TransUnion Associate Developer SQL/UNIX, Zebra Software Engineer I; Cisco Software Engineer already in Sheet), 7 set Closed (Rubrik Cloud: Azure row 5, Salesforce MTS Backend 206, Cisco 227/249/250, Google 251, Qualcomm 262), 0 board errors. 8 review-list roles rejected (Salesforce Full-Stack AI-Native, Cisco Technical Projects SE, Target Engineer 1+ yrs, Deutsche Bank 10+, AMD DevOps 6+, Ubisoft 5-8, BlackRock 4+, Citi 5+); review list empty.
- Inbox: 9 threads, all already handled, no updates; no prep notes. Digest sent (6 roles, 1 coming up). Hackathons/news skipped (evening run); web_checks not rotated.

## 2026-11-06 (08:00 IST watcher run)
- Scan: 1 new (Cisco Software Engineer 2023746, already in Sheet; row 249 set back to Open, row 162 also reopened), Pure Storage MTS-Exa (row 258) set Closed, 0 board errors. Sophos SRE and S&P Talent System Administrator rejected; review list empty.
- Inbox: 9 threads, all already handled, no updates; no prep notes. Digest sent (1 coming up, 4 hackathons, 2 news). web_checks: Flipkart (TurboHire page, nothing readable); Arcesium (429), Tcs (403), MakeMyTrip (timeout) not checked.
- The checkout was a detached HEAD; push with `git push origin HEAD:main`.

## 2026-11-06 (18:00 IST watcher run)
- Scan: 8 new, 6 added to Live rows 268-273 (Amex Infrastructure Engineer I (Abhinav), Cisco SE 2027198, JPMorgan BI Developer, NetApp Enterprise App Programmer, Sophos SE 1, Zebra SE-1; Microsoft SE and Salesforce MTS Backend already in Sheet), 150 Live and 4 Backup Posting cells set Closed from scanner state, 0 board errors. 10 review-list roles rejected (Qualcomm Voice AI, Morgan Stanley ED, Deutsche Bank AS, Redis SRE, Bosch x2, Zebra Prof I, Thomson Reuters 3-5 yrs, Wells Fargo 2+ yrs, Citi NetSuite); review list empty.
- Inbox: 9 threads, all already handled, no updates; no prep notes. Digest sent (6 roles, 1 coming up). Hackathons/news skipped (evening run); web_checks not rotated. Inbox queries ran without --applied-companies (no file built).
- Tip: write closed ids with null for untouched cells (update_values skips nulls) instead of reading the Posting column back.
- The checkout was a detached HEAD; push with `git push origin HEAD:main`.

## 2026-11-07 (08:00 IST watcher run)
- Scan: 2 new (Google Software Engineer, Payments and Zebra Software Engineer I added to Live rows 274-275; Salesforce Software Engineering AMTS reopened, row 118 set Open), Google SWE II Cloud (row 146) and Sophos SE 1 (row 272) set Closed, 0 board errors. 6 review-list roles rejected (Salesforce Accessibility Engineer and System Analyst, Amex Tech Ops x3, State Street Cloud Platform); review list empty.
- Inbox: Cisco Software Engineer 2022199 rejected (Live S17 = "Rejected 7 Nov"); other threads already handled. No prep notes. Digest sent (2 roles, 1 coming up, 5 hackathons, 2 news). web_checks: Atlassian (page unreadable) rotated; Arcesium (429) and MakeMyTrip (timeout) not checked.
- The checkout was on main; push with `git push origin HEAD:main` if detached.

## 2026-11-07 (18:00 IST watcher run)
- Scan: 0 new, 0 closed, 0 board errors. Analog Devices Embedded Software rejected (2+ yrs); review list empty. No Sheet rows to add.
- Inbox: Salesforce Software Engineering AMTS application confirmed (Live S118 = "Applied 7 Nov"); Cisco 2022199 and HackerRank threads already handled. No prep notes. Hackathons/news skipped (evening run); web_checks not rotated.
- Digest NOT sent: the Applied-by list could not be rebuilt from the Sheet in this run, and without it the digest listed 39 roles, most already applied. Nothing marked emailed, so the next run's digest carries the Salesforce confirmation.
- Checkout was a detached HEAD; push with `git push origin HEAD:main`.

## 2026-11-08 (08:00 IST watcher run)
- Scan: 1 new (Citi Frontend and Backend Disputes Analyst, Live row 276), Salesforce Software Engineering AMTS (row 118, Sudhanshu applied 7 Nov) and Zebra Software Engineer I (row 275) set Closed; Microsoft Software Engineer gone (row 228 still Open in Sheet, its id was not in the closed list). 1 board error (NXP HTTP 422). Review list empty.
- Inbox: 3 threads, all already handled, no updates; no prep notes. Digest sent (1 role, 1 coming up, Salesforce confirmation, 4 hackathons, 2 news). web_checks not rotated.
- Checkout was a detached HEAD; push with `git push origin HEAD:main`.

## 2026-11-08 (18:00 IST watcher run)
- Scan: 0 new, 1 closed (Amazon SDE I 10580013, Live row 156 set Closed), 1 board error (NXP HTTP 422, second day running). Review list empty.
- Inbox: Equifax Site Reliability Engineer - I rejected (Live S171 = "Rejected 8 Nov"); other threads already handled. No prep notes. Digest sent (1 coming up, 1 decision). Hackathons/news skipped (evening run); web_checks not rotated.
- Checkout was a detached HEAD; push with `git push origin HEAD:main`.

## 2026-11-09 (08:00 IST watcher run)
- Scan: 0 new, 1 closed (Zebra Software Engineer -1, Live row 273 set Closed), 1 board error (NXP HTTP 422, third day running; its API settings may be stale). Review list empty.
- Inbox: 3 threads (Equifax SRE rejection, Salesforce AMTS confirmation, Cisco 2022199 rejection), all already handled; no prep notes. Digest sent (1 coming up, 6 hackathons). News: searches turned up only aggregator posts and background IT-headcount stories, nothing from this week, so none picked. web_checks not rotated.
- Checkout was a detached HEAD; push with `git push origin HEAD:main`.

## 2026-11-09 (18:00 IST watcher run)
- Scan: 1 new (Cisco Software Engineer 2015025, already Live row 227; set back to Open), 4 closed (Rippling SWE I FullStack row 224, Swiggy SDE I row 266, Cisco 2027198 row 269 set Closed; Micron technician not in Sheet), 1 board error (NXP HTTP 422, fourth day running; its API settings are likely stale). 5 review-list roles rejected (Bosch Full Stack 3-6 yrs, Wells Fargo x2 2+ yrs, HP SDE Frontend 3-8 yrs, Target Engineer 1+ yrs); review list empty.
- Inbox: 3 threads, all already handled, no updates; no prep notes. Digest not sent (nothing new). Hackathons/news skipped (evening run); web_checks not rotated.
- Checkout was a detached HEAD; push with `git push origin HEAD:main`.

## 2026-11-10 (08:00 IST watcher run)
- Scan: 0 new, 1 closed (Microsoft Software Engineer ef:microsoft.com:200063426, not in Sheet), 1 board error (NXP HTTP 422, fifth day running; its API settings are likely stale). Review list empty. No Sheet changes needed.
- Inbox: 3 threads, all already handled, no updates; no prep notes. Digest sent (1 coming up, 5 hackathons). News: searches gave only aggregator posts and general IT-hiring background, nothing from this week, so none picked. web_checks not rotated.
- Checkout was a detached HEAD; push with `git push origin HEAD:main`.

## 2026-11-10 /apply (Sudhanshu's machine)
- 1 applied: Visa Intern REF083787W (Bengaluru), given as a link; it was not in the Sheet.
- Scanner gap: `companies.json` scans Visa's Workday site `Visa`, but India intern/early-career roles are posted on a
  second site, `Visa_Talent_Portal` (same tenant `visa`, wd5; the API there lists the Bengaluru Intern). Add that site
  (the scanner may need multi-site support for Workday) so these roles reach the Sheet.
- Visa Workday form notes added to boards.md.

## 2026-11-10 scanner: Workday extra sites + past-program filter (Sudhanshu's machine)
- `ats.workday` takes optional `"extra_sites": [...]` in a company's `ats` block; jobs from an extra site carry `_site`
  so `describe()`/`jd.py` ask the right site. A requisition listed on two sites (Visa has 13) is kept once, main site first.
  Visa now has `"extra_sites": ["Visa_Talent_Portal"]`.
- `filters.past_program()`: an internship ad naming only programs already over ("2026 Summer Internship Program" in
  Nov 2026) is rejected (`experience_verdict` reason "names the 2026 Summer internship program, already over").
  Without it, Visa_Talent_Portal would have added ~70 per-campus intern reqs that all carry last year's text.
- Ran `scan.py --only visa`: 6 Live rows (277-282): 3 New Grad SW Engineer 2027, SW Engineer REF087844W (reviewed ok),
  Software Engineer REF081660W, Software Engineering Intern REF087685W (2027 Summer). REF082722W rejected (prefers 2+ yrs).
  `last_scan.json` holds that Visa-only run until the next full scan.
- Visa's summer internship is for penultimate-year students (a Visa employee's 2026-program post: 2027 batch), so the
  2027 Summer intern row likely targets the 2028 batch.
- Referrals (Visa, Sudhanshu): 15 profiles, 0 About emails; 2 emails from employees' own posts. Method note in referrals/linkedin.md.
- `reviewed.json` decisions can carry `"title_ok": true`: an "ok" then passes a member's title rules too (for vague titles
  like Visa's plain "Intern" whose description is a Software Engineering Intern). Used for wd:visa:REF083787W (Live row 283).
- Visa: Sudhanshu applied to New Grad SWE REF083852W too; 2 referral drafts in his Gmail.

## 2026-11-10 (18:00 IST watcher run)
- Scan: 2 new on Live (rows 284-285: Amex Cybersecurity Engineer I (Abhinav only), Zebra Computer Vision Developer-1), 6 set Closed (Qualcomm 2027 Campus Hire row 27, Interim Intern 189, Camera 229, RF SW 264; AlphaGrep C++ 142; HPE Devops 242), 1 board error (NXP HTTP 422, sixth day running; settings likely stale). Qualcomm Graphics Development and Bosch Python Fullstack/Cloud rejected; review list empty.
- Inbox: 3 Visa application acknowledgements (Live S277, S282, S283 = "Applied 10 Nov"); Equifax, Salesforce, Cisco threads already handled. No prep notes. Digest sent (3 roles, 1 coming up). Hackathons/news skipped (evening run); web_checks not rotated.

## 2026-11-11 (08:00 IST watcher run)
- Scan: 0 new, 1 closed (NetApp Enterprise App Programmer, Live row 271 set Closed), 1 board error (NXP HTTP 422, seventh day running; settings likely stale). State Street Automation Engineer (10-12 yrs) rejected; review list empty.
- Inbox: 3 threads (Visa acks, Equifax, Salesforce), all already handled, no updates; no prep notes. Digest sent (1 role, 1 coming up, 5 hackathons). News: searches gave only aggregator posts and old IT-hiring stories, none picked. web_checks: Accenture (no listings readable); Oracle and Infosys (403), Arcesium (429) not checked.
- Checkout was a detached HEAD; push with `git push origin HEAD:main`.

## 2026-11-11 (18:00 IST watcher run)
- Scan: 4 new (Qualcomm 2027 Campus Hire and Zebra Software Engineer -1 already in Sheet; ServiceNow Applications Dev Engineer and Zebra Data engineer 1 added to Live rows 286-287, both Abhinav only), 3 gone (Philips C#/WPF row 252 and Rippling SWE-1 row 255 set Closed; Bosch CRM not in Sheet), 1 board error (NXP HTTP 422, eighth day running; settings likely stale). 8 review-list roles rejected (Elastic, HPE firmware, NetApp x2, Experian BI, Wells Fargo, Fidelity, Citi); review list empty.
- Inbox: 3 threads (Visa acks, Equifax, Salesforce), all already handled, no updates; no prep notes. Digest sent (1 role, 1 coming up). Hackathons/news skipped (evening run); web_checks not rotated (step 4 skipped this run).
- Checkout was a detached HEAD; push with `git push origin HEAD:main`.

## 2026-11-11 /apply (Sudhanshu's machine)
- Applied: Barclays Software Engineer, Pune (JR-0000105230), from a direct link. The posting is graded Assistant
  Vice President (asks for "extensive" Java/J2EE experience); applied on the person's explicit say-so.
- Barclays is in `companies.json` (barclays.wd3, External_Career_Site_Barclays) but `jobs.json` has no Barclays
  rows, so nothing from Barclays is in the Sheet. Worth checking whether the scanner reads it or filters everything
  (most Barclays India reqs are AVP/VP grade; "Assistant Vice President Expectations" in a description marks them).
- Workday notes added to boards.md: Barclays form details, and a questionnaire-matching pitfall.

## 2026-11-12 (08:00 IST watcher run)
- Scan: 2 new (Cadence Design Engineer I, Abhinav only, added to Live row 288; Cisco IT Software Engineer reopened, row 160 set Open), 0 closed, 1 board error (NXP HTTP 422, ninth day running; settings likely stale). HPE Firmware Developer (Security) rejected (2+ yrs); review list empty. The scan took ~5 min.
- Inbox: 3 threads (Visa acks, Equifax, Salesforce), all already handled, no updates; no prep notes. Digest sent (1 role, 1 coming up, 5 hackathons). News: searches gave only aggregator posts and old stories, none picked. web_checks not rotated (step 4 skipped).
- Sheet still shows Closed for rows the scanner has open (Qualcomm 27/236, JioStar 245, Cisco 249, Enterpret 253, Zebra 273); left as is, they were closed by hand or flap between scans.

## 2026-11-12 (18:00 IST watcher run)
- Scan: 10 new on the scan, 7 added to Live rows 289-295 (Amex Software Engineer I, Cisco Cloud Engineer (Abhinav), HPE PhD intern (Abhinav), Qualcomm Associate Engineer (Abhinav), Rubrik Cloud: Azure (Abhinav), Salesforce Software Engineering MTS, TransUnion Assoc Developer; Rippling x2 and Rubrik Product Infra were reopened, rows 197/205/224 set Open); Cadence 288, Cisco 213, Google 225, ServiceNow 286 set Closed. 1 board error (NXP HTTP 422, tenth day running; settings likely stale). 8 review-list roles rejected (Rubrik 2+ yrs, Sarvam Design Engineer, Target 1-3 yrs, Deutsche Bank AVP, Bosch HMI lead, BlackRock Data Engineer, Citi x2); review list empty.
- Inbox: 3 threads (Visa acks, Equifax, Salesforce), all already handled, no updates; no prep notes. Digest sent (3 roles, 1 coming up). Hackathons/news and web_checks skipped (evening run).
- Checkout was a detached HEAD; push with `git push origin HEAD:main`.

## 2026-11-13 (08:00 IST watcher run)
- Scan: 3 new (Target Analyst Facility Engineering, Abhinav only, Live row 296; Rippling SWE I and SWE-1 reopened, rows 210/255 set Open), 6 gone (Google YouTube Salesforce App Eng row 143, Amazon SDE I 10580011 row 157, Rippling Data Infra 197, Rubrik Product Infra 205, Google Payments 274, TransUnion 295 set Closed). 1 board error on the rescan-free run (Microsoft HTTP 429) plus NXP HTTP 422 (eleventh day running; settings likely stale). Review list empty.
- Inbox: 3 threads (Visa acks, Equifax, Salesforce), all already handled, no updates; no prep notes. Digest sent (1 coming up, 6 hackathons). News: searches gave only aggregator posts and old stories, none picked. web_checks not rotated (step 4 skipped).
- Checkout was a detached HEAD; push with `git push origin HEAD:main`.

## 2026-11-13 (18:00 IST watcher run)
- Scan: 6 new (Live rows 297-301: Amazon Data Engineer I (Abhinav), Cisco Software Engineer – Full Stack (review ok), Motorola Solutions Software Engineer I, PayPal Software Engineer, Qualcomm Engineer (Abhinav); Akamai SE and Microsoft SE already in Sheet), 4 set Closed (Amazon SDE I FTC row 152, Rippling SWE-1 255, Visa SW Engineer REF083852W 277, Salesforce MTS 294). 1 board error (NXP HTTP 422, twelfth day running; settings likely stale). Review list: Cisco ok; ServiceNow SE (3-5 yrs), Thomson Reuters SE (2-4 yrs), Trellix Vuln Mgmt (5+ yrs) rejected.
- Inbox: Visa SW Engineer REF083852W rejected (Live S277 = "Rejected 13 Nov"); other threads already handled. No prep notes. Digest sent (4 roles, 1 coming up, Visa rejection). Hackathons/news and web_checks skipped (evening run).
- Checkout was a detached HEAD; push with `git push origin HEAD:main`.

## 2026-11-14 (08:00 IST watcher run)
- Scan: 0 new, 5 closed (Stripe New Grad, Amex Infrastructure Engineer I row 268 and Rubrik Cloud: Azure row 293 set Closed; Zebra SE -1 and Akamai SE already handled). **Workday outage: 56 of 193 boards returned HTTP 521** (origin down, not stale settings), plus NXP HTTP 422 (thirteenth day). Those boards were not scanned this run, so nothing from Workday could be seen as new or closed. Review list empty.
- Inbox: 2 threads (Visa acks and rejection), all already handled; no prep notes. Digest sent (1 coming up, 4 hackathons). News: searches gave only aggregator posts and 2025 stories, none picked. web_checks not rotated (step 4 skipped).
- Checkout was a detached HEAD; push with `git push origin HEAD:main`.

## 2026-11-14 (18:00 IST watcher run)
- Scan: 0 new, 0 closed. **Workday outage continues: 56 Workday boards returned JSONDecodeError (non-JSON response) plus NXP HTTP 422 (fourteenth day)**, so Workday roles could not be seen. Review list empty; Sheet needed no changes.
- Inbox: 2 threads (Visa acks and rejection), already handled, no updates; no prep notes. Digest not sent (nothing new). Hackathons/news and web_checks skipped (evening run).

## 2026-11-14 scanner: Workday outage detection; NXP moved to hand checks (Sudhanshu's machine)
- Today's 56 Workday board errors (HTTP 521 in the morning, JSONDecodeError in the evening) were a Workday outage:
  the `wd1`/`wd5` boards redirect to `community.workday.com/maintenance-page` / `.../wday/drs/outage`
  ("Workday is currently unavailable"). The scanner was fine and closed nothing wrongly (errored boards are skipped).
- `ats.http` now raises `SITE DOWN (...)` for a redirect to a Workday maintenance/outage page, or HTTP 521 from
  myworkdayjobs.com, and `scan.py` prints one `DOWN` line listing those boards instead of an `ERR` line for each.
  Rerun `/scan-jobs` once the outage clears.
- NXP: its Workday API has answered HTTP 422 to every search since about 1 Nov, while the `careers` site still lists
  2026 postings. Its `ats` block is renamed `ats_disabled`, so NXP is now "unscanned" (step 4 web checks).
  Rename it back to `ats` to try the API again. Its one open state row (wd:nxp:R-10065731, not a software role) stays as is.

## 2026-11-15 (08:00 IST watcher run)
- Scan: 0 new, 0 closed, 0 board errors (Workday outage over: 192 boards scanned). 3 review-list roles rejected (Qualcomm WLAN Test, HP Data Scientist, HP AI and Automation Developer 3-5 yrs). No Sheet changes needed.
- Inbox: Visa SW Engineer second rejection mail (14 Nov; role/req not named, job_id null; Status cells unchanged). No prep notes. Digest sent (1 coming up, Visa decision, 3 hackathons). News: only aggregator posts and old stories, none picked.
- web_checks: NXP (500), Arcesium (429), MakeMyTrip (timeout), Navi/Oracle/TCS/Infosys (403) not checked; not rotated.
- Checkout was a detached HEAD (git pull failed); push with `git push origin HEAD:main`.

## 2026-11-15 (18:00 IST watcher run)
- Scan: 0 new, 0 closed, 0 board errors (192 boards, 96 matching open roles); review list empty. No Sheet changes needed.
- Inbox: 2 threads (Visa rejection mails, already handled), no updates; no prep notes. Digest not sent (nothing new; building the applied-ids file from the Sheet by hand was unreliable, and without it the digest wrongly lists applied roles, so it was skipped). Hackathons/news and web_checks skipped (evening run).
- Checkout was a detached HEAD; push with `git push origin HEAD:main`.

## 2026-11-16 (08:00 IST watcher run)
- Scan: 0 new, 1 closed (Microsoft Software Engineer ef:microsoft.com:200063426, no Sheet row by that Job ID), 1 board error (Salesforce HTTP 429). HPE Linux System Support/Admin rejected; review list empty. No Sheet changes needed.
- Inbox: Stripe SE Intern application confirmation (15 Nov, already Applied 16 Oct in Sheet; a Stripe security-code mail was handled, not recorded), Visa rejections already handled. Digest sent (1 confirmation, 3 hackathons). News: only aggregator posts, none picked. web_checks not rotated.
- `inbox.py record|column` take the file before the options. Built applied-ids file from the Live sheet (Applied by contains Sudhanshu) for digest.py.

## 2026-11-17 (08:00 IST watcher run)
- Scan: 4 new (Bosch STIBO STEP Jr Developer, Backup row 9, fits Sudhanshu + Abhinav; Google Forward Deployed Engineer Intern 2027, JPMorgan 2027 ReEntry Program and Qualcomm Engineer- Camera, Live rows 302-304, all Abhinav only), 7 Live rows set Closed (Amazon x3, SingleStore x2, Google SWE II Corp Eng, Observe.AI). **63 of 192 boards errored with HTTP 429 (Workday rate limit, nearly every Workday tenant)**, so Workday roles were not seen this run. Review list: Rubrik SE, Expedia AppSec, Commvault SE (Python), Bosch Embedded rejected.
- Inbox: HackerRank SDE Intern Chakra round complete (16 Nov, Live S21 left as "Interview invite 4 Nov"); Stripe SE Intern confirmation and Visa rejections already known. No prep notes. Digest sent (1 role, 3 hackathons). News: only aggregator posts and old stories, none picked. web_checks not rotated.
- Checkout was a detached HEAD; push with `git push origin HEAD:main`.

## 2026-11-17 (18:00 IST watcher run)
- Scan: 1 new (Amazon SDE UTR - Pick Stage, 1 yr, added to Live row 305), 4 closed (Amazon Alexa for Shopping, Jump HPC, Intel SW App Dev, JPMorgan BI Developer; all already Closed or no row), **57 of 192 boards errored with HTTP 429 (Workday rate limit again)**. 13 review-list roles rejected (JPMorgan Python Analyst 3+ yrs, Intel x3, Snowflake FDE 3+, AMD x4, Bosch ServiceNow x2 7-12 yrs, Zebra CV Dev 2-5 yrs, Microsoft Platform Engineer).
- Inbox: 4 threads, all already handled, no updates; no prep notes. Digest skipped: no reliable applied-ids file (it would re-list applied roles such as Stripe). Hackathons/news and web_checks skipped (evening run).
- Checkout was a detached HEAD; push with `git push origin HEAD:main`.

## 2026-11-17/18 (Abhinav's machine: /apply + /referrals)
- Applied 16 roles over two days (PayPal, HPE x4, Amazon x2, Cisco x4, Qualcomm x3, Visa x2); marked in Live.
- Set Closed in Live: Jump (173), Visa (279, 281), BlackRock (168), Intel (244), eBay (247), HPE Intern remote (69; also
  `data/manual_jobs.json`). 19 roles wait on sign-ins (Workday accounts, Oracle codes, portals).
- Referrals: 5 drafts (Visa, Google, Amex, Cisco, Amazon); Referrals/Referral status cells filled for Live 66, 278, 280,
  289, 290, 297, 298, 305. LinkedIn post search by email domain (`"visa.com" referral`) is the method that found work emails.
- Board notes added: Visa "Something went wrong" recovery, HPE alert/parse behaviour (boards.md); LinkedIn/Gmail (linkedin.md).
- `scripts/build_resume.py`: page count uses pypdf when pdfinfo is missing (Windows).
- `scripts/jd.py` on Windows needs `PYTHONUTF8=1`, and Workday returned HTTP 429 on 8 of 9 calls (same rate limit as the scanner).


## 2026-11-18 (08:00 IST watcher run)
- Scan: 1 new (Rubrik Software Engineer Product Infra: Core Services, already in Live row 205; set back to Open), 2 closed (Amex Cybersecurity Engineer I row 284, Zebra Data engineer 1 row 287 set Closed), **60 of 192 boards errored with HTTP 429 (Workday rate limit again)**, so Workday roles were not seen. Amazon SDE Agentic Data Infrastructure (3+ yrs) rejected; review list empty.
- Inbox: Rubrik Software Engineer Product Infra rejected 17 Nov (Live S205 = "Rejected 17 Nov"); Stripe SE Intern and Visa mails already known. No prep notes. Digest sent (1 role, Rubrik decision, 3 hackathons). News: only aggregator posts, none picked. web_checks not rotated.
- Checkout was main (pull ok); built applied-ids file from Live (Applied by contains Sudhanshu).

## 2026-11-18 (18:00 IST watcher run)
- Scan: 16 new on the first scan (Live rows 306-318: Amazon SDE International Seller Services, Commvault Engineer- Dev (Abhinav only), Hevo Data Associate SDE, Qualcomm Engineer (Abhinav only), 9 Zebra 2027 6-month Software Engineering interns; PayPal x2 and Razorpay Frontend were already in the Sheet), 3 set Closed (Amazon Alexa for Shopping row 9, JPMorgan row 270, Amazon UTR row 305), **59 of 192 boards errored with HTTP 429 (Workday rate limit again)**. Review list: Qualcomm Power Integrity, GitLab Release Engineer, ServiceNow SE (2+ yrs), Bosch Embedded all rejected.
- Inbox: 4 threads, all already handled, no updates; no prep notes. Digest sent (3 roles); applied-ids built from Live+Backup Applied by. Hackathons/news and web_checks skipped (evening run).
- 2026-11-18: apply: Zebra posted '2027 (6 Month) Internship - (Bengaluru) Software Engineering' as 9 reqs (Live 310-318); 8 applied, JR103671 skipped (its description is a Data Science intern despite the SWE title); Zebra Workday form notes added to boards.md. referrals: 1 role, 9 profiles, 3 emails, 6 drafts.
- 2026-11-18: `scripts/build_resume.py` now guards against a hand-replaced `me/resume.pdf`: `--check` (run before any
  resume is uploaded or attached; /apply, /tailor-resume and /referrals now do) fails when the PDF's hash differs from
  `me/.resume.pdf.sha256`, and builds refuse until `me/resume.tex` is synced and rebuilt with `--synced` (the hand-made PDF is
  kept as `me/resume-handmade-<date>.pdf`). **Each machine's first check fails** because no stamp exists yet: compare
  `me/resume.pdf` with `me/resume.tex`, sync, then run `python3 scripts/build_resume.py --synced me/resume.tex`.

## 2026-11-19 (08:00 IST watcher run)
- Scan: 0 new, 3 closed (Rubrik Product Infra Live 205 and Commvault Engineer- Dev Live 307 set Closed; PayPal iOS already Closed), **60 of 192 boards errored with HTTP 429 (Workday rate limit again)**. Equifax Software Engineer (J00179384) left unjudged: jd.py got 429.
- Inbox: Zebra 2027 intern confirmations (8 mails, 18 Nov; recorded once with job_id null, Status cells unchanged); Rubrik rejection, HackerRank Chakra and Stripe mails already known. No prep notes. Digest sent (Zebra JR103671 role, 3 hackathons, 2 news: Qualcomm and Salesforce India layoffs). web_checks not rotated.
- Checkout was a detached HEAD; push with `git push origin HEAD:main`.

## 2026-11-19 (Sudhanshu's machine: /apply + /referrals)
- Applied 4 (Cisco Full Stack 2029300, Visa SW Engineer REF084471W, Amex SWE I 26015127, Hevo Associate SDE); marked in Live
  rows 298, 278, 289, 308. iRage row 141 Applied by back-filled (applied 2026-10-31).
- Set Closed: Live 227 (Cisco 2015025, not accepting applications), 243 (HPE 1216116, filled).
- Skipped on posting rules: Cisco 2026640, KLA 2636690, HPE 1210369, Zebra JR103371, Bosch STIBO (Backup).
- Referrals: 2 drafts (Cisco, Amex) from employees' own posts via `"<domain>" referral` post search; Hevo none; 0 profile views.
- Board notes (boards.md): Cisco JS-output blocking, Oracle resume swap on a repeat application, Visa reattaching the old resume.
  LinkedIn logged out mid-run (linkedin.md).
- `scripts/jd.py` on Windows: Workday returned 403/429 for Cisco, HPE and Visa; read those postings in the browser.

## 2026-11-19 (18:00 IST watcher run)
- Scan: 4 new (Paytm Backend Intern added to Live row 319; Amazon SDE I Hyderabad, PayPal Android, Stripe New Grad already in Sheet), 0 closed, 49 of 192 boards errored with HTTP 429 (Workday rate limit again). 7 Bosch review-list roles rejected (ETL 8+ yrs, automotive embedded).
- Inbox: 3 application confirmations (Visa SW Engineer, Amex SWE I, Cisco; Live S278 and S289 = Applied 19 Nov; Cisco mail names no role, job_id null); Rubrik, HackerRank, Zebra mails already known. No prep notes. Digest sent (Paytm, 3 confirmations). Hackathons/news and web_checks skipped (evening run).
- Checkout was a detached HEAD; push with `git push origin HEAD:main`.

## 2026-11-20 (08:00 IST watcher run)
- Scan: 0 new, 3 closed (PayPal Backend (Java) Live 237, PayPal Software Engineer 300 and Amex SWE I 289 set Closed), **56 of 192 boards errored with HTTP 429 (Workday rate limit again)**. Ciena Security Engineer rejected (title rules); review list empty.
- Inbox: 6 threads, all already handled, no updates; no prep notes. Digest sent (2 hackathons; no news picked: only aggregator/old results). web_checks not rotated.
- Applied-ids file was rebuilt from Live Applied by read in row blocks (E2:E80, E81:E150, ... ); reading the whole column at once makes row alignment error-prone because empty cells are blank arrays.
- Checkout was a detached HEAD; push with `git push origin HEAD:main`.

## 2026-11-20 (18:00 IST watcher run)
- Scan: 8 new (Live rows 320-326: Agoda SWE Internship 2027, Rubrik Winter Intern, Qualcomm CPU Software Engineer, Zebra 2027 SWE Intern JR103237 fit Sudhanshu + Abhinav; Microsoft Cloud Solution Architecture Entry Level, Qualcomm CPU - Engineer, Workday AI Platforms Engineer Abhinav only; Rubrik Core Services already in Sheet), 5 closed (Pure Storage rows 101 and 107, Rippling SWE I row 210 and FullStack row 224, Paytm intern row 319 set Closed), **56 of 192 boards errored with HTTP 429 (Workday rate limit again)**. Review list: 7 rejected (AMD x2, Bosch bootloader, Motorola R69469-1 and R69470 (2+ yrs), Motorola Field Engineer x2); Motorola Full Stack Developer R70746 left unjudged (jd.py got 429).
- Inbox: Amex SWE I 26015101 rejected 20 Nov (Live S165), Paytm Backend Intern application confirmed (Live S319 = Applied 20 Nov; row 319 now Closed on the board); other mails already handled. No prep notes. Digest skipped: no reliable applied-ids file (would re-list applied roles). Hackathons/news and web_checks skipped (evening run).
- Note: Job ID is Live column N (Notes is M). Checkout was a detached HEAD; push with `git push origin HEAD:main`.

## 2026-11-21 (08:00 IST watcher run)
- Scan: 3 new (Icertis Intern - AI Engineering and PayPal ML Engineer Fraud added to Live rows 327-328; Equifax SE I already in Sheet), 11 closed (Light & Wonder R322935 row 81, 9 Zebra intern reqs rows 310-318, Microsoft Cloud Solution Architecture row 321 set Closed), **51 of 192 boards errored with HTTP 429 (Workday rate limit again)**. Tekion Network Operations rejected; Equifax Software Engineer J00179384 still unjudged (jd.py 429).
- Inbox: 7 threads, all already handled, no updates; no prep notes. Digest sent (6 roles, 4 hackathons; no news picked: only aggregator/old results). web_checks: Arcesium 429, MakeMyTrip timeout, Navi and Oracle 403, so not rotated.
- Applied-ids/companies were built with a temporary TEXTJOIN/FILTER formula in Changelog!H1:H3 (cleared after reading); it is far more reliable than aligning blank cells by hand.
- Checkout was a detached HEAD; push with `git push origin HEAD:main`.

## 2026-11-21 (18:00 IST watcher run)
- Scan: 1 new (BlackRock Software Engineer (Python,SQL,React) PMG R264722, Live row 329, fits Sudhanshu + Abhinav), 1 closed (BlackRock R265956, already Closed), **49 of 192 boards errored with HTTP 429 (Workday rate limit again)**. Review list: BlackRock Python Developer (Securities Lending) 3+ yrs and AI/ML Engineer 5+ yrs rejected.
- Inbox: 7 threads, all already handled, no updates; no prep notes. Digest sent (BlackRock). Hackathons/news and web_checks skipped (evening run).
- Checkout was a detached HEAD; push with `git push origin HEAD:main`.

## 2026-11-22 (08:00 IST watcher run)
- Scan: 0 new, 0 closed, **56 of 192 boards errored with HTTP 429 (Workday rate limit again)**. Review list empty; no Sheet rows needed.
- Inbox: 7 threads, only a Zebra confirmation unseen (already recorded 18 Nov; thread marked handled, no event). No prep notes. Digest sent (4 hackathons; no news picked: only aggregator results). web_checks not rotated.
- Applied-ids built with a temporary TEXTJOIN formula in Changelog!H1:H4 (cleared after reading). Checkout was a detached HEAD; push with `git push origin HEAD:main`.

## 2026-11-22 (18:00 IST watcher run)
- Scan: 0 new, 1 closed (Icertis Intern - AI Engineering, Live row 327 set Closed), **52 of 192 boards errored with HTTP 429 (Workday rate limit again)**. Review list empty.
- Inbox: 6 threads, 5 already handled; a second Paytm confirmation marked handled (no event). No prep notes. Digest not sent (nothing new once applied roles were excluded). Hackathons/news and web_checks skipped (evening run).
- Applied-ids built with a temporary TEXTJOIN formula in Changelog!H1:H2 (cleared). Checkout was a detached HEAD; push with `git push origin HEAD:main`.

## 2026-11-22 (/apply + /referrals, one member's machine)
- 12 applications submitted from local data (Agoda, Rubrik, Hevo, PayPal, Qualcomm x3, Icertis, Amazon, Zebra x2, BlackRock, Workday). The Google Sheets connector wasn't loaded, so **Applied by is not yet marked** for these; that member's Claude will mark them once the connector is on. TransUnion 19043143's job page is gone (Posting should be set Closed).
- Board findings added to `.claude/skills/apply/boards.md` (PayPal, Icertis Oracle, Agoda, Rubrik, Amazon, BlackRock / Workday / Zebra Workday tenants). NXP Workday showed the maintenance page again.
- Referral notes: Apollo's search API is now behind Cloudflare Turnstile; use the People UI with filters in the URL (see `linkedin.md`).

## 2026-11-22 (Sudhanshu: /apply + priority companies)
- Apply: 3 applied (Agoda SWE Internship 2027 Live 320, Rubrik Winter Intern 8166523 Live 324, Zebra intern JR103237 Live 326),
  TransUnion 19043143 (Live 267) set Closed, 12 skipped on years/degree rules. Board notes for Agoda, Rubrik intern form,
  Zebra resume reattach, Tesla mokahr in boards.md.
- New member option `priority_companies` in team.toml (regexes on company name). `digest.py` lists fitting roles at those
  companies first in a "Priority companies" section, never cuts them at MAX_ROLES, and leads the subject with
  "PRIORITY: <company> <title>". Sudhanshu: Oracle, Samsung, Yamaha.
- Oracle now has a board: Oracle Recruiting Cloud `eeho.fa.us2.oraclecloud.com`, site `CX_45001` (the old web check got 403).
  A dry run found 0 matches and 5 review-list titles; Oracle states "Career Level - IC1" for entry level, IC2+ is experienced.
- New company `yamaha-motor-solutions` (no API, tier -1 from old fresher listings). scan-jobs step 4 now checks unscanned
  priority companies every morning run, on top of the 8-company rotation.

## 2026-11-23 (08:00 IST watcher run)
- Scan: 0 new, 2 closed (Agoda SWE Internship 2027 Live row 320 and Zebra intern JR103237 row 326 set Closed), **60 of 193 boards errored with HTTP 429 (Workday rate limit again)**. Oracle review list (5) and an Agoda multi-role post rejected (IC2+/SRE/senior).
- Inbox: Agoda, Rubrik, Zebra intern confirmations (22 Nov) recorded; Status S320 and S326 set. Digest sent (3 confirmations, 4 hackathons; no news: search returned only old/aggregator items). web_checks: Yamaha (careers 503; search found only old fresher drives and a 2025 female-only D365 support role), Arcesium 429, Navi 403; not rotated.
- Applied-ids/companies built with a temporary TEXTJOIN formula in Changelog!H1:H2 (cleared). Checkout was a detached HEAD; push with `git push origin HEAD:main`.

## 2026-11-23 (18:00 IST watcher run)
- Scan: 5 new on Live (rows 330-334: Amazon SDE Shiptech and New Relic Software Engineer 1 fit Sudhanshu + Abhinav; APT Portfolio DevOps, CRED fraud analytics engineer, Google SWE II Cloud Abhinav only; Commvault x2 already in Sheet), 6 set Closed (Pure Storage MTS-Perf 99, Meraki Labs x2 84/174, Rubrik Core Services 205, Razorpay Frontend 259, Workday AI Platforms 325), **53 of 193 boards errored with HTTP 429 (Workday rate limit again)**. Review list (LinkedIn test posting, ServiceNow Go/K8s 2+ yrs, NetApp IT infra, APT Network Engineer) all rejected.
- Inbox: Cisco Full Stack 2029300 rejected 23 Nov (Live S298); Zebra, Rubrik, Paytm x2, Agoda x2 and Amex mails already known. No prep notes. Digest sent (Amazon, New Relic, 1 rejection). Hackathons/news and web_checks skipped (evening run).
- Helper formulas in Changelog!H1:H10 used and cleared. Checkout was a detached HEAD; push with `git push origin HEAD:main`.

## 2026-11-23 Workday 429s: cause and new Workday scanning (Sudhanshu's machine)
- Every watcher run since 17 Nov 18:00 lost 49-60 of the 66 Workday boards to HTTP 429. Not the cloud IP: a local
  dry run failed 53 of 66 the same way. Workday's job API is now behind Cloudflare; a non-browser client gets only a
  few requests per several minutes per IP, counted across all of myworkdayjobs.com, and repeated 429s extend the block
  (this machine stayed blocked >10 min after testing). Python urllib is refused where a lone curl got through; not
  worked around on purpose.
- New Workday path (`scripts/applier/ats.py`, `scripts/scan.py`):
  - Each site is listed from its sitemap (`https://<host>/<site>/siteMap.xml`, one request lists every posting; Cisco
    1390) instead of 20-posting API pages. India is read from the URL's location slug (`_slug_in_india`; misses a
    posting whose *primary* location is abroad). Titles from slugs are replaced by the stored title for known jobs and
    by the posting's own title/locations when a new one is described.
  - All Workday requests go through `_wd_http`: one at a time, 20 s apart (`APPLIER_WD_GAP`), in a single-thread lane
    beside the other boards. A 429 waits 180 s and retries once; a second 429 pauses Workday for the rest of the run.
  - Halves: `--workday auto` (default) scans the morning half before 13:00 IST and the evening half after (35/31 boards,
    stable crc32 split); `--only` implies all; `--workday all|am|pm|none` overrides. Skipped boards keep their roles.
  - An open job missing from a sitemap is closed only if its own page answers 404/410/400 (`workday_alive`); NVIDIA's
    sitemap listed only 100 of ~2000 postings. Sitemaps with a round count are printed as maybe cut short; set
    `"list": "search"` on such a tenant's `ats` to use the old API sweep (also paced) instead.
  - A description that hits a 429 is no longer judged blind and cached; the job is retried next run.
  - Sitemaps are cached 3 h in git-ignored `data/cache/` so the second scan.py in a watcher run costs nothing.
- Tested offline with Workday mocked (listing, ids, closing, new-job titles). **Not yet verified live**: this machine
  was still blocked. The 2026-11-24 08:00 watcher run is the first real test; check its `Workday:` summary line and
  any round-count sitemaps.
- `scripts/jd.py` and `scan.py` now read files as UTF-8 (jd.py crashed on Windows without PYTHONUTF8=1).

## 2026-11-24 (08:00 IST watcher run) - first live test of the Workday sitemap scan
- **Workday sitemaps still blocked**: the am half (35 boards) made 3 requests, then PAUSED after repeated HTTP 429 (Salesforce got HTTP 406 on its sitemap). 35 Workday errors, 0 from other boards; 162 boards scanned fine. The cloud IP is rate-limited on the very first sitemap requests, so the sitemap approach has not been shown to work here yet. Check the 18:00 run (pm half) before changing anything.
- Scan: 0 new, 2 closed (Rubrik Software Engineer - Winter Intern Live 324 and New Relic Software Engineer 1 Live 334 set Closed). Review list: GitLab Applied AI Engineer (Enterprise AI) rejected.
- Inbox: 8 threads, all already handled, no updates; no prep notes. Digest sent (2 hackathons: AgentX, CodeEncoders; no news picked, only aggregator/old results). web_checks not rotated this run. Status column unchanged.
- Applied lists built with a temporary TEXTJOIN formula in Changelog!H1:H4 (cleared). Checkout may be a detached HEAD; push with `git push origin HEAD:main`.

## 2026-11-24 (Sudhanshu: priority companies)
- Paytm added to Sudhanshu's `priority_companies` (now Oracle, Samsung, Yamaha, Paytm). Paytm is already scanned
  (Lever `paytm`, 189 postings on 24 Nov), so no by-hand morning check is needed.

## 2026-11-24 (18:00 IST watcher run) - Workday pm half still blocked
- **Workday sitemaps still 429 in the pm half**: 4 requests, then PAUSED; 31 Workday boards skipped (plus NVIDIA sitemap HTTP 406, Thoughtworks Greenhouse 404 = board gone, check its settings). 126 other boards fine. Sitemap approach has now failed in both halves from the cloud IP; needs a different approach (not more requests).
- Scan: 2 new (Amazon SDE I IIT BHU, fits Sudhanshu + Abhinav, Live row 335; Google SWE II AI Security, Abhinav only, row 336), 2 Commvault closed (already Closed in Sheet). Review list empty.
- Inbox: PayPal Data Engineer confirmed (Live S204 = Applied 24 Nov); Isocode Labs take-home reviewed, interviews to follow, no date (Status left as OA invite). Digest sent (1 role, 1 confirmation). Hackathons/news and web_checks skipped (evening run).
- Applied-by list built with temporary TEXTJOIN formulas in Changelog!H1:H2 (cleared). Detached HEAD: push with `git push origin HEAD:main`.

## 2026-11-25 (08:00 IST watcher run) - Workday am half still blocked
- **Workday still 429**: am half made 2 requests then PAUSED; 35 Workday boards skipped (31 left for pm). Thoughtworks Greenhouse board 404 (board gone; check its settings). 162 other boards fine. Scan took ~3 min. Sitemap approach has now failed in 3 runs from the cloud IP.
- Scan: 2 new, both Abhinav-only (Google Data Engineer, Oracle Systems Engineer 1; Live rows 337-338), 0 closed. Review list: Oracle Autonomous DB SRE rejected. Second scan.py skipped on purpose (more Workday requests would only extend the block).
- Inbox: 7 threads, all already handled, no updates; no prep notes. Digest sent (16 roles, 3 hackathons, 2 news). Hackathon picks are weak fits (feed had mostly non-SDE events).
- web_checks: Yamaha WebSearch found no current opening (only 2025 support-engineer listings); careers pages for Yamaha (503), Arcesium (429), MakeMyTrip (timeout), Navi/TCS/Infosys (403) failed, so web_checks.json not rotated.
- Applied-by lists built with temporary TEXTJOIN formulas in Changelog!H1:H4 (cleared). Detached HEAD: push with `git push origin HEAD:main`.

## 2026-11-25 apply (5 links)
- 0 applied, 1 closed: all 5 links already had an application. Onsurity SDE (Live 94, manual) is closed on
  LinkedIn: Posting and manual_jobs.json set to Closed.
- boards.md: thejobcompany.co.in apply_page links go to LinkedIn; check its "Application submitted" / closed state there.

## 2026-11-25 (18:00 IST watcher run) - Workday pm half still blocked
- **Workday still 429**: pm half made 2 requests then PAUSED; 31 Workday boards skipped (35 left for am). Thoughtworks Greenhouse 404 again (board gone; fix or remove its settings). 158 boards scanned, 32 errors. Second scan.py skipped on purpose.
- Scan: 6 new (Live rows 339-343: Amazon SDE I University Talent Acquisition, Hevo Data Associate SDE Pune, PayPal Android and Web fit Sudhanshu + Abhinav; Qualcomm Engineer-PPAT Abhinav only; Rubrik Product Infra already in Sheet), Oracle Systems Engineer 1 (row 338) set Closed. Review list: Amex Associate-Tech Ops and Paytm Forward Deployed Engineer rejected.
- Inbox: 7 threads, all already handled, no updates; no prep notes. Digest sent (4 roles). Hackathons/news and web_checks skipped (evening run).
- Applied lists taken from the saved Live read (no Changelog helper formulas needed). Detached HEAD: push with `git push origin HEAD:main`.

## 2026-11-25 (/apply + /referrals, one member's machine)
- 7 applications (Enterpret ML Intern, Rubrik CPD Winter Intern 8166537, Oracle Systems Engineer 1 350359, and from the
  evening Workday scan: Hevo Associate SDE Pune, Cisco SE 2025113, Philips Engineering Intern 594338, Qualcomm Engineer-PPAT); several queued
  roles turned out to be earlier applications (Hevo, TI, Amazon SDE I x4). Sheets connector still not loaded, so **Applied by
  is not marked** for these; that member's Claude will mark them once it is on.
- Board notes in `boards.md` (Oracle ORC returning-profile fixes and required Experience item, TI duplicate page, Lever
  hidden baseTemplate field, Greenhouse India phone picker, amazon.jobs apply URL). Referral-site notes in `linkedin.md` (Snov.io).

## 2026-11-26 (08:00 IST watcher run) - Workday scanning works again
- **Workday scan worked**: all 66 boards read in one run (377 requests via curl, Workday API, 0 PAUSED). 193 boards scanned, 2 errors (Thoughtworks Greenhouse 404 = board gone, remove or fix its settings; Nasdaq curl 56 connection reset). Scan took ~25 min in the cloud. Second scan.py was cheap (3 requests, cached).
- Scan: 3 new then 2 more after review (Live rows 344-353: Cisco SE x2 and UI Engineer, KLA x2, Light & Wonder Associate SE (Java), Visa SW Engineer 6-24 months, plus Abhinav-only Deutsche Bank Scrum Master, Micron ESSD Firmware, PTC Associate Software Analyst). 9 rows set Closed (Stripe intern, Cisco x2, HPE x2, Target, Google FDE intern, Amazon SDE I IIT BHU, PayPal Android). Stripe New Grad is gone from the board but has no Sheet row.
- Review list: 15 judged (Visa and Cisco UI ok; 13 rejected); 18 still unjudged (Intel Lab Engineer x4, HPE, NVIDIA, DB, Cisco security...).
- Inbox: Amex Software Engineer I 26014930 rejected 25 Nov (Live S193). Other 7 threads already known. No prep notes. Digest sent (5 roles, 1 rejection, 4 hackathons; news: nothing reliable found). Yamaha WebSearch: only old listings.
- Checkout is a detached HEAD; push with `git push origin HEAD:main`.

## 2026-11-26 (18:00 IST watcher run)
- Workday scan worked again: 66 boards, 392 requests, 0 PAUSED; 193 boards scanned, 1 error (Thoughtworks Greenhouse 404, board gone; remove or fix its settings). Scan took ~19 min.
- Scan: 12 new then 9 Live rows added (354-362: Cisco SE, Citi Application Developer Programmer Analyst, FamPay Backend Intern, KLA Full Stack, Rubrik UI Winter Intern fit Sudhanshu + Abhinav; NVIDIA Power Architecture x3 and Qualcomm DSP Systems Abhinav only); APT Portfolio DevOps (row 330) set Closed; New Relic ASE gone again. Zebra intern and Razorpay Frontend were already in the Sheet.
- Review list: 15 rejected (Citi Java 4+ yrs, HPE x4, Intel x5, DB x2, Cisco DevSecOps, State Street, Atlan, NVIDIA firmware); 5 still unjudged (HPE x4, AMD security).
- Inbox: 5 threads, 4 already handled; Hevo Associate SDE asks for details via a form (recorded as other). Status cells S7/S320 date drift fixed. No prep notes. Digest sent (5 roles). Hackathons/news skipped (evening run). web_checks: Yamaha 503, Arcesium 429, MakeMyTrip timeout, so not rotated.
- Detached HEAD: push with `git push origin HEAD:main`.

## 2026-11-26 (one member's machine: scan, IBM sweep, /apply)
- Scan (local, Workday via curl worked: 66 boards, 341 requests, no Cloudflare pause): 1 new (Philips Software Intern
  Chennai 596114, fits Sudhanshu + Abhinav, closes 28 Nov), 1 closed (Zebra 2027 6-month SWE intern Bengaluru). Errors:
  microsoft, atlassian, meesho, cred (connection dropped, one-offs), salesforce (curl reset), thoughtworks Greenhouse 404
  (third run in a row: board gone, fix or remove its `ats`). Review list: 5 HPE + 1 AMD all rejected (2+ yrs, PhD+5,
  mentoring, evangelist, senior security). **Sheets connector not attached here: new row / Closed not written; the
  watcher's next run will sync them.**
- IBM: the scanner's filter (IBM's own "Entry Level"/"Internship" tag) finds only 2 India roles; IBM tags ~3,200 of
  ~3,700 India postings "Professional". Swept ~25 software-titled ones by hand: all 3-12 yrs except **Software Developer -
  Confluent 138999 (0.6-1 yr, React/TS frontend)**, now in `manual_jobs.json` (fits both). ~310 IBM Consulting "Application
  Developer-*" / "Applied AI Specialist" postings looked year-free, but **every IBM job page has a "Years of Experience:
  N - M" field** (below the description; the earlier text check missed it). 2026-11-27: all 263 AI-titled India postings
  (Applied AI Specialist, Technical Consultant-AI Integration, Data Scientist, Data Engineer-ML, ML Engineer, Security
  Consultant-AI) read: lowest 2-4, 11 at 3-4, the rest 5-25. None entry level. Confluent 138999's field says 1-2
  (description says 0.6-1). Scanner idea: read this field from the job page in Chrome, or treat IBM "Professional" as 2+.
- Applied (1 member): IBM 138999, Philips 596114. IBM apply flow and Philips popup notes in `boards.md`.


## 2026-11-27 (08:00 IST watcher run)
- Workday scan worked (66 boards, 162 requests via curl, 0 PAUSED); 193 boards scanned, 1 error (Thoughtworks Greenhouse 404, board gone; fix or remove its `ats`). First scan.py was killed by my own 10-min timeout; rerun with `python3 -u` in the background took ~25 min.
- Scan: 1 new (NVIDIA Power Architecture Engineer, Abhinav only). Sheet: added Live rows 363-364 (NVIDIA; Philips Software Intern 596114 fits both) and Backup row 10 (IBM Software Developer - Confluent 138999, from manual_jobs), 3 Changelog rows. No rows needed Closed. Review list empty.
- Inbox: 5 threads, all already handled, no updates; no prep notes. web_checks: Yamaha 503, Arcesium 429, MakeMyTrip timeout, Navi/TCS 403; none rotated. Yamaha WebSearch: only old listings.
- Digest sent (3 roles, 4 hackathons; news: nothing reliable found).

## 2026-11-27 (18:00 IST watcher run)
- Workday via curl worked (66 boards, 379 requests, 0 PAUSED); 193 boards scanned, 1 error (Thoughtworks Greenhouse 404, board gone; fix or remove its `ats`).
- Scan: 7 new (CloudSEK SDE Intern Frontend, Google SWE II Full Stack, Meesho SWE I Backend fit Sudhanshu + Abhinav; Google SWE II Cloud and eBay MTS 1 Abhinav only; Akamai SE and Salesforce MTS Backend already in Sheet), 2 closed (Qualcomm Engineer- Camera row 304, Philips Software Intern row 364 set Closed). Sheet: Live rows 365-369 added, 2 closed, 7 Changelog rows. Review list: 10 rejected (Mastercard QA automation, DB x2, Bosch x4, eBay MTS 2 x2, Fidelity Java).
- Inbox: FamPay Backend Engineering Intern application confirmed (Live S356 = Applied 27 Nov); Hevo sender not on the list (blocked); others handled. No prep notes. Digest sent (4 roles). Hackathons/news skipped (evening run).
- web_checks: Arcesium 429, MakeMyTrip timeout, Navi/Infosys 403, Yamaha 503; none rotated.
- Detached HEAD: push with `git push origin HEAD:main`.

## 2026-11-28 (08:00 IST watcher run)
- Workday via curl worked (66 boards, 370 requests, 0 PAUSED); 193 boards scanned, 1 error (Thoughtworks Greenhouse 404, board gone; fix or remove its `ats`).
- Scan: 3 new (Cisco Software Engineer 2029326 added to Live row 370; Cisco SE Full Stack 2029300 reopened, Live row 298 set Open; IBM Data Engineer-Data Platforms-AWS is Abhinav only). Citi Application Developer Programmer Analyst (row 355) set Closed. Review list empty. 3 Changelog rows.
- Inbox: 5 threads, all already handled, no updates; no prep notes. Digest sent (1 role, 5 hackathons; news: nothing reliable found, searches returned only aggregators/old items).
- web_checks: iRage intern page still lists (already applied); Yamaha 503, WebSearch only old listings.
- Detached HEAD: push with `git push origin HEAD:main`.

## 2026-11-28 (18:00 IST watcher run)
- Workday via curl worked (66 boards, 365 requests, 0 PAUSED); 193 boards scanned, 1 error (Thoughtworks Greenhouse 404, board gone; fix or remove its `ats`). Scan: 0 new, 0 closed, review list empty. No Sheet changes needed.
- Inbox: 4 threads, all already handled, no updates; no prep notes. Digest not sent (nothing new once applied rows were excluded). Hackathons/news skipped (evening run). web_checks: Arcesium 429, MakeMyTrip timeout; none rotated.
- Tip: in Live, `Job ID` is column N (M is Notes); a digest built without `--applied` wrongly lists applied roles.
- Detached HEAD: push with `git push origin HEAD:main`.
## 2026-11-28 (one member's machine: /apply + /referrals, Apple)
- Applied (1 member): Apple Junior Fullstack Engineer - ETS, Hyderabad (200694892-1052, 0-2 yrs). Not in the Sheet: Apple's
  board isn't scanned for it (companies.json `apple` points at one early-careers page). Apple apply flow notes in `boards.md`.
- Referrals for that role: 2 Gmail drafts, 2 LinkedIn DMs (counts only).

## 2026-11-29 (08:00 IST watcher run)
- Workday via curl worked (66 boards, 365 requests, 0 PAUSED); 193 boards scanned, 1 error (Thoughtworks Greenhouse 404, board gone; fix or remove its `ats`). Scan: 0 new, 0 closed, review list empty. No Sheet changes needed.
- Inbox: 6 threads, 1 new (Agoda SE Internship 2027 application confirmed; not in the Sheet); no Status changes, no prep notes. Digest sent (1 confirmation, 5 hackathons; news: searches returned only aggregators/old items). web_checks: Yamaha 503, Arcesium 429; none rotated.
- Detached HEAD: push with `git push origin HEAD:main`.

## 2026-11-29 (/apply + /referrals, Sudhanshu's machine)
- 6 applications submitted: 3 from the Sheet (Live 340, 362, 365; Applied by and Resume set) and 3 outside it. Matrice AI
  (Live 83) is left for the person (its form asks for no AI help).
- Referrals: 9 LinkedIn connection requests with notes and 1 company-inbox email, approved by the member before sending.
  Referral cells filled on Live 83, 340, 362, 365.
- Board and LinkedIn notes added (`boards.md`, `linkedin.md`).


## 2026-11-29 (18:00 IST watcher run)
- Workday via curl worked (66 boards, 364 requests, 0 PAUSED); 193 boards scanned, 1 error (Thoughtworks Greenhouse 404, board gone; fix or remove its `ats`). Scan: 0 new, 0 closed, review list empty. No Sheet rows needed.
- Inbox: 4 threads recorded: Franklin Templeton Associate Software Engineer rejected (not matched to a Sheet row), applications confirmed for CloudSEK SDE Intern Frontend (Live S365 = Applied 29 Nov), Rubrik and Flex (not in Sheet / role unnamed). No prep notes. Digest sent (4 application updates). Hackathons/news skipped (evening run); web_checks not rotated.
- Detached HEAD: push with `git push origin HEAD:main`.

## 2026-11-30 (08:00 IST watcher run)
- Workday via curl worked (66 boards, 347 requests, 0 PAUSED); 193 boards scanned, 1 error (Thoughtworks Greenhouse 404, board gone). Scan: 0 new, 6 closed; Live rows 265, 276, 303, 353 (State Street, Citi, JPMorgan, Visa) set Closed, Changelog appended; Akamai/JioStar not open in Sheet. Review list empty.
- Inbox: 7 threads, all already handled, no updates; no prep notes. Digest sent (3 hackathons; news searches returned only old/aggregator items). Yamaha careers 503; web_checks not rotated.
- Detached HEAD: push with `git push origin HEAD:main`.

## 2026-11-30 (one member's machine: /apply + /referrals)
- 7 applications submitted from the Sheet (Live 345, 346, 356, 361, 362, 365, 370); Sheets connector off, so Applied by is not marked yet.
- Referral drafts made privately (Gmail drafts and LinkedIn texts, nothing sent); no Sheet referral cells touched.
- Lookup-site notes added to `linkedin.md`.

## 2026-11-30 (18:00 IST watcher run)
- Workday via curl worked (66 boards, 358 requests, 0 PAUSED); 193 boards scanned, 1 error (Thoughtworks Greenhouse 404, board gone). Scan: 9 new, 5 closed. Sheet: Live rows 371-374 added (Cisco Data Engineer, Qualcomm Associate Engineer, State Street Tech Early Career: Abhinav only; Nielsen AI/ML Data Scientist I: both), Salesforce MTS Backend (206) and Zebra Software Engineer, I (275) set back to Open, 4 set Closed (rows 347, 350, 356, 368), 10 Changelog rows. Review list: AMD Compiler Optimization Engineer and Zebra Enterprise Systems Analyst Advisor rejected.
- Inbox: 7 threads, all already handled, no updates; no prep notes. Digest sent (1 role: Nielsen). Hackathons/news skipped (evening run); web_checks not rotated.
- Detached HEAD: push with `git push origin HEAD:main`.

## 2026-12-01 (08:00 IST watcher run)
- Workday via curl worked (66 boards, 346 requests, 0 PAUSED); 193 boards scanned, 1 error (Thoughtworks Greenhouse 404, board gone). Scan: 2 new (Cisco Cloud Engineer added to Live row 375, Abhinav only; Zebra 2027 Internship JR103480 reopened, row 315 set Open), 6 closed (Salesforce MTS Backend row 206, Google SWE II Cloud and AI Security rows 333, 336 set Closed; State Street, Target, Akamai not open in Sheet). Review list: Cisco Software Engineer 2030800 (2-4 yrs) and Oracle Autonomous DB SRE rejected. 5 Changelog rows.
- Inbox: HPE WLAN Engineer 1217772 and 1217768 "position closed" (Live S203, S214 = Position closed 1 Dec); Franklin Templeton, Rubrik, Flex, Fam, CloudSEK, Agoda, Hevo already handled/blocked. No prep notes. Digest sent (2 updates, 3 hackathons; news: only aggregator results). web_checks not rotated (skipped this run).
- Detached HEAD: push with `git push origin HEAD:main`.

## 2026-12-01 (18:00 IST watcher run)
- Workday via curl worked (66 boards, 370 requests, 0 PAUSED); 193 boards scanned, 1 error (Thoughtworks Greenhouse 404, board gone). Scan: 3 new, all already in Sheet (Philips Software Intern 596114 and Qualcomm Camera Firmware reopened: Live rows 364, 109 set Open; Target Facility Engineering Analyst row 296 Open, Abhinav only), 3 closed (Rubrik CPD Winter Intern row 4, Amazon Data Engineer I row 297, Zebra 2027 Internship JR103480 row 315 set Closed). 2 Changelog rows. Review list: 9 rejected (Deutsche Bank x2, Pure Storage Salesforce Dev, AMD x2, Nasdaq, KLA, Barclays, Fidelity QA).
- Inbox: TrueFoundry application confirmed (Live S137 = Applied 1 Dec); CloudSEK/Agoda senders blocked; others already handled. No prep notes. Digest not sent (only the TrueFoundry confirmation and an already-applied Cisco role). Hackathons/news skipped (evening run); web_checks not rotated.
- Detached HEAD: push with `git push origin HEAD:main`.

## 2026-12-02 (08:00 IST watcher run)
- Workday PAUSED: Cloudflare challenge on curl at the first request, so 66 Workday boards were not scanned this run (no closures read from them; second scan not rerun). Other boards: 1 error (Thoughtworks Greenhouse 404, board gone). Scan: 1 new (Google SWE II YouTube, Live row 382, fits both). Review list: Microsoft Software Engineering 200069188 rejected (2+ yrs). 1 Changelog row.
- Inbox: 6 threads, all already handled, no updates; no prep notes. Digest sent (6 roles, TrueFoundry confirmation, 6 hackathons; news: only aggregator/old results). web_checks not rotated.
- Detached HEAD: push with `git push origin HEAD:main`.

## 2026-12-02 (18:00 IST watcher run)
- Workday PAUSED again (Cloudflare challenge on curl at the first request; 66 Workday boards not scanned, so no closures read from them). Other boards: 1 error (Thoughtworks Greenhouse 404). Scan: 0 new, 0 closed; 3 Oracle Autonomous Database SRE roles rejected. No Sheet changes.
- Inbox: 8 threads, all already handled, no updates; no prep notes. Digest sent (5 roles). Hackathons/news skipped (evening run); web_checks not rotated.
- Digest gotcha: `digest.py --applied` wants Job IDs, not company names. Build the file from the Sheet's Job ID column (N) for rows whose Applied by names the member (Live and Backup).
- Detached HEAD: push with `git push origin HEAD:main`.

## 2026-12-02 (night: Workday-only scan from a member's machine)
- Both of today's watcher runs had Workday paused (Cloudflare challenge on curl at the first request). Run locally with
  `APPLIER_WD_GAP=6 py -3.14 scripts/scan.py --only <all Workday ids>`: all 66 boards read, no challenge, 375 requests,
  ~50 min. HP and Light & Wonder hit network errors and were read on the second pass (0 errors, 10 requests).
- 8 new: 6 added as Live rows 383-388 (Mastercard SWE I x2, Cisco SE x2, Citi Apps Dev Programmer Analyst 2, Light &
  Wonder Associate Back-End Engineer); Salesforce MTS Backend (206) and Workday AI Platforms (325) set Open.
  5 closed: rows 275, 296, 364, 374 set Closed (Intel GPU Logic row 256 already was). 10 Changelog rows.
- Salesforce JR350272: its description request returned HTTP 403 (Workday also sends that for removed postings), so
  its Open state and "no experience level stated" are unconfirmed.
- Review list: Expedia Security Engineer II and Intel Yield Engineer rejected.
- No inbox, digest or web checks in this run; the next watcher digest should pick up the new roles.
- `--only` leaves `last_scan.json` holding Workday results only until the next full scan.

## 2026-12-02 (night: /apply run from a member's machine)
- 2 applications submitted (recorded in `Applied by`). Rows 206 (Salesforce JR350272), 353 (Visa REF090607W) and 379
  (Visa intern via Unstop, also closed in `manual_jobs.json`) set Closed: the employer pages no longer exist.
- Row 378 (`manual:microsoft:software-developer-indeed`): the Indeed page shows INR 3.75 LPA, remote; it looks unlikely
  to be Microsoft's own posting. Check it before sending anyone's resume.
- UBS graduate board lists no Pune roles; Cisco careers search shows nothing for UHR / 2027; Deutsche Bank unchecked.
- Committed the manual job entries left uncommitted by an earlier session.

## 2026-12-03 (08:00 IST watcher run)
- Workday PAUSED a third run running (Cloudflare challenge on curl at the first request; 66 Workday boards not scanned, so no Workday closures read). Other boards: 1 error (Thoughtworks Greenhouse 404), Microsoft HTTP 429 on first scan. Scan: 2 new (Oracle Advanced Services Engineer 1, Abhinav only; TI AI/ML Engineer approved from review list, JD is a template with XX placeholders, both members), 1 closed (Google SWE II Google Cloud, Live row 367 set Closed). Amazon SDE Contractor RoW SC Tech (amazon:10616535) was missing from the Sheet and added. Live rows 389-391; 4 Changelog rows.
- Inbox: IsoCode Labs intern rejected (Live S73 = Rejected 2 Dec); Mastercard SWE I R-293577/R-293578 confirmed (S383-384 = Applied 2 Dec; also a referral email for R-293577). No prep notes. Digest sent (5 roles, 2 updates, 4 hackathons; news: only aggregator/old results). web_checks: Yamaha only (search found nothing current); Arcesium 429, Navi 403, Infosys 403, YMSLI and MakeMyTrip 503/timeout.
- `sheet_rows.py` changelog lists every closed job ever dated today; write only the real changes.
- Detached HEAD: push with `git push origin HEAD:main`.


## 2026-12-03 (18:00 IST watcher run)

Scan: PayPal SWE and Qualcomm Associate Engineer added to Live (they were missing from the Sheet after the morning commit); 8 Live rows set Closed (Google, Oracle, Amazon, TrueFoundry intern, 4 Qualcomm). 6 review-list roles rejected (Sarvam, AMD firmware, 3 Bosch, OpenAI). Workday paused again (Cloudflare challenge via curl), so Workday boards were not scanned. Microsoft got HTTP 429 and Thoughtworks Greenhouse 404 (board slug stale). Web checks: 8 companies tried, almost all blocked (403/429/500); dates rotated. Inbox: 1 new (HackerRank intern, not selected). Digest sent (Cisco, PayPal).

## 2026-12-03 (night) Workday scanner slowed
- Workday was paused in the last four watcher runs (2 Dec 08:00 and 18:00, 3 Dec 08:00 and 18:00): Cloudflare challenge
  on curl. `WD_GAP` raised from 2 s to 6 s (`scripts/applier/ats.py`; scan-jobs step 2 updated: run scan.py in the
  background, about 50 min). 6 s is what the 2 Dec local Workday-only run used with no challenge.
- Not proven to fix the cloud runs: both 2 Dec runs and the 3 Dec 08:00 run were challenged on the very first request, which no
  gap between requests can change. Check the next runs' `Workday:` line. If they still pause at request 1, run the
  Workday boards from a member's machine as on 2 Dec; don't try to get around the challenge.
- One application submitted from a member's machine (a Zebra requisition not yet in the Sheet); its twin requisition
  JR104101 was posted the same day, both closing 6 Dec.

## 2026-12-03 (late) /apply + /referrals from a member's machine
- 1 application submitted (Zebra intern twin requisition JR104101, not in the Sheet yet; closes 6 Dec). boards.md: Zebra
  dropdowns set by script wrote wrong values; use real clicks and read back.
- Referrals for that role: 7 profiles opened, 1 email (a mutual connection, intro ask), 3 drafts; nothing sent. linkedin.md:
  2nd-degree search shows which connection is the mutual.

## 2026-12-04 /apply from a member's machine (Startuparena tab)
- 3 applications from the new "Startuparena fresher jobs" tab (Lever, Keka, Workable); 3 skipped (experience, unpaid, not SDE).
- Board notes added for Keka (resume parse; text CAPTCHA the person types), Lever and Workable.
- Many Startuparena companies use Keka/Zoho/Workable and are not in data/companies.json yet.

## 2026-12-04 (08:00 IST watcher run)
- Workday PAUSED again (Cloudflare challenge on curl; 66 Workday boards not scanned). Other errors: Microsoft HTTP 429, Thoughtworks Greenhouse 404 (stale slug). Scan: 0 new, 2 closed (IBM Data Engineer-Data Platforms-AWS not in Sheet; Google SWE II YouTube, Live row 382 set Closed). Review list: AMD AI Performance Modeling, Oracle ADB SRE, Microsoft IC3 (4+ yrs) rejected. No Live/Backup rows added.
- Inbox: 3 application confirmations (Zebra 2027 intern, Wayground SE intern, Richpanel Full Stack intern; none in the Sheet); Status column unchanged. No prep notes. Digest sent (3 confirmations, 2 hackathons, 1 news item from an aggregator). web_checks not rotated.

## 2026-12-04 (18:00 IST watcher run)
- Workday PAUSED again (Cloudflare challenge at the first curl request; 66 boards not scanned). Other errors: Microsoft HTTP 429, Thoughtworks Greenhouse 404 (stale slug). Scan: 1 new (New Relic Software Engineer 1, already in Live row 334), 1 closed (TI AI/ML Engineer, Live row 391 set Closed). Review list: Rubrik Enterprise Apps, Oracle Network Developer 2, AMD BSP rejected. No rows added.
- Inbox: HackerRank SDE Intern rejected (Live S21 = Rejected 4 Dec); other threads already handled. No prep notes. Digest sent (1 update). Hackathons/news skipped (evening run); web_checks not rotated.

## 2026-12-05 (08:00 IST watcher run)
- Workday PAUSED again (Cloudflare challenge at the first curl request; 66 boards not scanned). Other errors: Thoughtworks Greenhouse 404 (stale slug). Scan: 1 new (Oracle Application Solution Developer 1, both members, Live row 394), 1 closed (New Relic SE 1, row 334 already Closed). Review list: Amex Associate-Tech Ops Engineering rejected. Changelog row added.
- Inbox: 11 threads, all already handled, no updates; no prep notes. Digest sent (1 priority role, 3 hackathons, 2 news). web_checks: Cognizant (404), Capgemini, LTIMindtree (moved to ltm.com/careers), IMC (nothing listed), Yamaha and Paytm searches (no current fresher SDE posting).

## 2026-12-05 (18:00 IST watcher run)
- Workday PAUSED again (Cloudflare challenge at the first curl request; 66 boards not scanned). Other errors: Thoughtworks Greenhouse 404 (stale slug). Scan: 0 new, 0 closed, review list empty. No Sheet rows added or closed.
- Inbox: Oracle application confirmed and an Oracle referral invite (Application Solution Developer 1) recorded; others already handled. No prep notes. Digest sent (4 roles, 1 confirmation). Hackathons/news skipped (evening run); web_checks not rotated.
- Note: the digest's `--applied` file must be built from the Sheet's Applied by and Job ID columns (Live: E and N; M is Notes). This run built it partly from memory of earlier applies, so a role Sudhanshu already applied to (Amazon 10580013, Mastercard R-293577) may have been listed.

## 2026-12-06 /referrals from a member's machine
- 1 company (IsoCode Labs): 3 profiles opened, 0 emails, 2 LinkedIn notes drafted; nothing sent. Referral cells filled on Live 73.

## 2026-12-06 /apply from a member's machine (Startuparena tab, stipend filter)
- Read all 2,748 rows of the Startuparena tab: 53 SDE/AI intern rows, about 24 at startups not yet applied to. Only one
  states a stipend near ₹40k/month (iion AI Engineering Intern, Keka, remote, ₹30-40k): 1 application submitted.
- Stated elsewhere: Datastraw ₹6k, Acowale "10K+"; most others say nothing or "as per company standards".
  Closed: Selah Digital, Lokal App React Native, Olyv, vecmocon Frappe. Pointo interns ask 1-2 years.
- The tab has no pay column; Keka pages are server-rendered (curl reads the stipend), Zoho Recruit and Workable need a browser.
- Later the same day: 6 more Startuparena interns with no stated stipend applied (Karya via Greenhouse; Infilect x2, Oneture,
  enveu, Minfy via Keka), 1 already applied (Discover Dollar), 1 skipped (CashFlo needs C#/.NET).
- Keka: filling fields by setting the native input/select value and firing input/change/blur events works (names like
  `firstName`, `mobilePhone.countryCode`, `gender` = 1 for Male, `workExperience.months`, `currentSalary.amount`,
  `standardFields.availability.answer`, `candidateConsent`). Several Keka forms can be prepared in tabs and the person types
  all CAPTCHAs in one go. A second application at the same company can get "already reviewing your application".

## 2026-12-06 (08:00 IST watcher run)
- Workday PAUSED again (Cloudflare challenge at the first curl request; 66 boards not scanned, no Workday closures read). Other error: Thoughtworks Greenhouse 404 (stale slug). Scan: 0 new, 0 closed, review list empty. No Sheet rows added or closed; Status column unchanged.
- Inbox: Karya application confirmed (not in the Sheet); 10 other threads already handled. No prep notes. Digest sent (1 confirmation, 3 hackathons; no current news found, only old aggregator results).
- web_checks: IsoCode Labs (open, remote, ₹50k/month), Ressl AI (404), EA (already closed), Smytten (page shows nothing), Deloitte (redirect), Yamaha and Paytm searches (no current fresher SDE posting) rotated.
- Detached HEAD: push with `git push origin HEAD:main`.
- Same day, full-time fresher roles from the Startuparena tab: 3 applied (Skylark Drones, SmartDocs, Toddle via Keka);
  State Street, Crowe and Broadridge early-career postings are gone from Workday; 8 skipped (degree/IIT-only/experience/closed).

## 2026-12-06 (18:00 IST watcher run)
- Workday PAUSED again (Cloudflare challenge at the first curl request; 66 boards not scanned). Other error: Thoughtworks Greenhouse 404 (stale slug). Scan: 0 new, 0 closed. Review list: Bosch Embedded SW Developer rejected. No Sheet rows added or closed.
- Inbox: 8 threads, all already handled, no updates; no prep notes. No digest sent (nothing new once applied roles were excluded). Hackathons/news skipped (evening run); web_checks not rotated.

## 2026-12-07 (08:00 IST watcher run)
- Workday PAUSED again (Cloudflare challenge at the first curl request; 66 boards not scanned). Other error: Thoughtworks Greenhouse 404 (stale slug). Scan: 1 new (Stripe Software Engineer, New Grad, gh:stripe:8130876; was missing from the Sheet though applied 28 Oct per inbox; added as Live row 395 with Status "Applied 28 Oct", Applied by left empty), 0 closed, review list empty.
- Inbox: 8 threads, all already handled, no updates; no prep notes. Digest sent (2 hackathons only; every open role already applied). No news found (aggregator/old results only). web_checks not rotated.
- The digest's `--applied` file was reconstructed from Sheet Applied by (Live E) and handoff notes; Cisco 2026331 and Mastercard R-293578 are applied by Sudhanshu.
- Detached HEAD: push with `git push origin HEAD:main`.

## 2026-12-07 (18:00 IST watcher run)
- Workday PAUSED again (Cloudflare challenge at the first curl request; 66 boards not scanned). Other error: Thoughtworks Greenhouse 404 (stale slug). Scan: 2 new (AlphaGrep Devops Engineer, Qualcomm Camera Firmware Engineer, both Abhinav only; Live rows 396-397), 3 closed (Amazon SDE I FinOps FP&A row 13, PayPal SE Web row 342, Oracle Application Solution Developer 1 row 394 set Closed). Review list: Qualcomm FOSS Engineer, Bosch VM Brakes BSW CAN x2 rejected. Changelog rows added.
- Inbox: 8 threads, all already handled, no updates; no prep notes. No digest sent (nothing new). Hackathons/news skipped (evening run); web_checks not rotated.
- Detached HEAD: push with `git push origin HEAD:main`.

## 2026-12-06 /referrals from a member's machine (8 AI startups outside the Sheet)
- 8 companies from an outreach-site list, none in the Sheet: 28 contacts named from LinkedIn search/People pages, 0 profile views, 0 emails.
- linkedin.md: notes on Growith.io, Kontxt.dev, Concord AI pages.

## 2026-12-06 /referrals from a member's machine (LucentraCode)
- 2 profiles opened, 2 emails the people published themselves (own portfolio / GitHub README; LinkedIn Contact info had none).
  Both 2nd/3rd-degree Message buttons were InMails, not free. Company careers page has an open remote AI Engineer Intern
  role (Tally form); not in the Sheet or companies.json.

## 2026-12-07 /apply from a member's machine (2 links)
- 1 submitted (Ashby; not in the Sheet), 1 skipped (asks 4-6 years). Ashby form notes added to boards.md.

## 2026-12-07 hiring routes checked for 6 AI startups outside the Sheet
- No fresher role open at Noveum (all 2+ yrs; hey@noveum.ai takes resumes), Neuphonic (Ashby `neuphonic`), Codvo.ai
  (its Freshteam board is gone), Kontxt.dev (frontend role closed), Voicegain (contact form has a Careers topic) or
  Concord AI (no careers page).

## 2026-12-08 (08:00 IST watcher run)
- Workday PAUSED again (Cloudflare challenge at curl; 66 boards not scanned). Other errors: Thoughtworks Greenhouse 404 (stale slug), Microsoft HTTP 429 on rescan. Scan: 0 new, 1 closed (HackerRank SDE Intern, Live row 21 set Closed; changelog row added). Review list: Elastic SRE rejected.
- Inbox: 8 threads, all already handled, no updates; no prep notes. Digest sent (4 hackathons, 1 news). web_checks not rotated.
- Detached HEAD: push with `git push origin HEAD:main`.

## 2026-12-08 (18:00 IST watcher run)
- Workday PAUSED again (Cloudflare challenge at curl; 66 boards not scanned). Other errors: Thoughtworks Greenhouse 404 (stale slug), Microsoft HTTP 429. Scan: 3 new (Amazon SDE I University Talent Acquisition, NetApp Software Engineer (approved from review list), Nielsen AI/ML Data Scientist I; Live rows 398-400), 5 set Closed (Pure Storage MTS-Exa, Qualcomm x3, CloudSEK SDE Intern Frontend). Review list: Commvault Gainsight, Elastic Platform Infra, AMD C++ x2 rejected. Changelog rows added.
- Inbox: Oracle Application Solution Developer 1 rejected (Live S394 = Rejected 8 Dec), Visa Intern rejected (not in Sheet); other confirmations (Zebra, Karya, Wayground, Richpanel, Oracle) already handled/not in Sheet. No prep notes. Digest sent (3 roles, 2 rejections). Hackathons/news skipped (evening run); web_checks not rotated.
- Detached HEAD: push with `git push origin HEAD:main`.

## 2026-12-08: YC Work at a Startup check
- Read by hand in the person's signed-in Chrome (not scanned). `/jobs/<id>` fetched with `Accept: text/html` carries the
  job in its `data-page` JSON; a 404 means the posting is gone. The list view's job ids come from the search response it
  makes when the sort changes.
- Wider startup sweep (same day): public Ashby/Greenhouse/Lever/Workable APIs for YC slugs, Wellfound role pages (the
  "N years of exp" tag helps, but read the posting), HN "Who is hiring" via hn.algolia.com. ycombinator.com job pages
  return 429 after a burst. Companies found are not in `companies.json` yet.

## 2026-12-08 (night: Workday-only scan from a member's machine)
- All 66 Workday boards read, no Cloudflare challenge. Nasdaq got HTTP 403 once and read fine on a retry.
- The first full run in the background was stopped by Claude Code for low system memory. What worked: foreground
  batches of 4 boards (`scan.py --only a,b,c,d`), each saving its own results; keep each call under 10 minutes
  (Citi alone takes about 8).
- Sheet: 8 new Live rows 401-408; rows 80, 217, 265, 296 set Open again; rows 232, 280, 283, 298, 325, 344, 370, 383,
  384, 387, 388 set Closed (all 14 closures in state checked against their own pages). 23 Changelog rows.
- Review list: 24 judged, 2 ok (Cisco Cloud Engineer 2033846 and 2031649: software work under a "Cloud" title, so
  they fit only members whose title rules allow it).
- No inbox, digest or web checks. `last_scan.json` holds only the last `--only` run until the next full scan.
- 2026-12-08: `/apply` startup run: 5 applications sent (3 Ashby, 1 Workable, 1 by email); form notes in boards.md.

## 2026-12-09 (08:00 IST watcher run)
- Workday PAUSED again (Cloudflare challenge at curl; 66 boards not scanned). Other error: Thoughtworks Greenhouse 404 (stale slug). Scan: 0 new, 0 closed. Review list: Microsoft Software Engineering (ef:microsoft.com:200069558, 2+ yrs) rejected. No Sheet rows needed.
- Inbox: 5 application confirmations (Apna, Composio, Docsdocs, Gridbricks, Binocs.co; none in Sheet), 1 HackerRank marketing mail ignored; no tests/interviews, no prep notes. Digest sent (4 roles, 3 hackathons, 1 news). web_checks not rotated.
- Detached HEAD: push with `git push origin HEAD:main`.

## 2026-12-09 (18:00 IST watcher run)
- Workday PAUSED again (Cloudflare challenge at curl; 66 boards not scanned). Other errors: Thoughtworks Greenhouse 404 (stale slug), Microsoft HTTP 429. Scan: 0 new, 1 closed (Texas Instruments Software Engineer, Live row 192 set Closed; changelog row added). Review list: Oracle NetSuite Java Full Stack (5+ yrs), GitLab QA Engineer, AMD BIOS/UEFI (7-12 yrs) rejected.
- Inbox: 9 threads, all already handled, no updates; no prep notes. Digest sent (1 role: Citi Application Developer Programmer Analyst). Hackathons/news skipped (evening run); web_checks not rotated.
- Detached HEAD: push with `git push origin HEAD:main`.

## 2026-12-10 (08:00 IST watcher run)
- Workday PAUSED again (Cloudflare challenge at curl; 66 boards not scanned). Other errors: Thoughtworks Greenhouse 404 (stale slug), Microsoft HTTP 429. Scan: 1 new (Oracle Software Developer Engineer, approved from review list; Live row 409), 1 closed (NetApp Software Engineer, Live row 399 set Closed). Review list: Qualcomm DDR Lead (4-8 yrs) and Commure Security Eng (5+ yrs) rejected. Changelog rows added.
- Inbox: 2 application confirmations (Zebra 2027 intern, HUD; HUD not in Sheet), no tests/interviews, no prep notes. Digest sent (1 role, 4 hackathons, 2 news). web_checks not rotated.
- Detached HEAD: push with `git push origin HEAD:main`.

## 2026-12-10 (18:00 IST watcher run)
- Workday PAUSED again (Cloudflare challenge at curl; 66 boards not scanned). Other error: Thoughtworks Greenhouse 404 (stale slug). Scan: 3 new (PayPal Software Engineer, Android R0139456 added to Live row 410; Microsoft SE and Qualcomm Interim Intern 2027 already in Sheet), 0 closed. Review list: Twilio SE (L2) Applied Search rejected (2+ yrs). Changelog row added.
- Inbox: Paytm Intern - Telco rejected (not in Sheet), Zebra/HUD/Visa mails already handled; no tests/interviews, no prep notes, Status column unchanged. Digest sent (1 role). Hackathons/news skipped (evening run); web_checks not rotated.
- Detached HEAD: push with `git push origin HEAD:main`.

## 2026-12-11 (08:00 IST watcher run)
- Workday PAUSED again (Cloudflare challenge at curl; 66 boards not scanned). Other error: Thoughtworks Greenhouse 404 (stale slug). Scan: 0 new, 2 closed (PayPal Software Engineer R0138639, Live row 392 set Closed; Bosch senior lab engineer not in Sheet). Review list empty. Changelog row added.
- Inbox: 11 threads, all already handled, no updates; no prep notes. Digest sent (4 hackathons, 2 news). web_checks: Yamaha (ymsli.com 503; search found nothing current) and TrueFoundry (page title only) rotated.
- Detached HEAD: push with `git push origin HEAD:main`.

## 2026-12-09 /apply (Sudhanshu's machine)
- Applied: Zebra 2027 (6 Month) Internship Software Engineering JR104331 (Live row 408; Applied by + Resume set). Board note (Workday phone prefill, dropdown mis-clicks) in boards.md.

## 2026-12-09 /apply startups (Sudhanshu's machine)
- 4 more startup applications sent (3 YC Work at a Startup messages, 1 Ashby); board notes in boards.md. Not in the Sheet.

## 2026-12-09 /apply from LinkedIn search (Sudhanshu's machine)
- LinkedIn Jobs past-24h Easy Apply search: 4 applications sent (none in the Sheet), 4 skipped for pay, degree or term rules. LinkedIn Easy Apply notes added to boards.md.

## 2026-12-10 Applier-2 merged into this repo
- The evidence/matching tooling (`applier2/`, `config.toml`, `data/skills.toml`, 7 skills, UI templates) now lives here; `config.toml` `[applier] root = "."`. Skill `/onboard` of Applier-2 was renamed `/onboard-evidence` (applier's `/onboard` unchanged). See CLAUDE.md "Evidence & matching". Needs `.venv` (Python 3.12) and `models/` (git-ignored). Old `E:\Sudhanshu\Projects\Applier-2` folder left in place, not deleted.

## 2026-12-10 Tailor UI + repo tidy
- New Tailor page at `/` (`start-ui.cmd` / `python -m applier2 serve --open`): paste a JD, ranked projects/bullets, skill gaps, auto-tailor, drag-and-drop editing, one-page fit, PDF download named `<First> <Role>.pdf`. Code: `applier2/studio.py`, `templates/studio.html`; tests in `tests/` (13, stdlib unittest). Fit Map moved to `/fit`; old Resume Studio kept as `/resumes` ("Resume Library").
- Known limits: ranking is skills + bi-encoder similarity (no cross-encoder, for speed); regex JD parser unless an LLM parse is cached; drag-and-drop verified with synthetic events (Chrome automation can't start native drags), not yet by hand.

## 2026-12-11 startup lead search from a member's machine
- Read-only search (nothing applied); the list stays in that member's `me/`. Methods that worked, for next time:
  - Wellfound: `/role/l/<role>/india?page=N` and `/location/india` carry all listings in `__NEXT_DATA__`
    (`yearsExperienceMin`, pay, date). Fetching them in the signed-in tab with ~2.5 s gaps gave ~2,400 listings with
    no block. Job links need the title slug (`/jobs/<id>-<slug>`); the bare id 404s. "0 years" tags are often wrong
    (one said 7+ in the text), so read the posting.
  - YC Work at a Startup: the list's search response (hook XMLHttpRequest, change the sort, scroll) gives all job ids.
  - LinkedIn post search was nearly useless for startup hiring; job search with a past-3-days filter was better.

## 2026-12-11 (18:00 IST watcher run)
- Workday PAUSED again (Cloudflare challenge at curl; 66 boards not scanned). Other error: Thoughtworks Greenhouse 404 (stale slug). Scan: 1 new (Google Software Engineer, Security/Privacy, Abhinav only; Live row 411), 2 closed (Amazon SDE Shiptech row 331, Hevo Data Associate SDE- Pune row 340 set Closed). Review list: Databricks AI FDE rejected. Changelog rows appended (use append_values; update_values hits the grid limit).
- Inbox: 11 threads, all already handled, no updates; no prep notes. Digest not sent (nothing new). Hackathons/news skipped (evening run); web_checks not rotated.
- Detached HEAD: push with `git push origin HEAD:main`.

## 2026-12-12 (08:00 IST watcher run)
- Workday PAUSED again (Cloudflare challenge at curl; 66 boards not scanned). Other errors: Microsoft HTTP 429, JPMorgan HTTP 302, Thoughtworks Greenhouse 404 (stale slug). Scan: 0 new, 0 closed, review list empty. No Sheet changes needed.
- Inbox: 8 application confirmations (Certa, Swift, BuildUForward, Cypherock Wallet, SoraSignals, ethereal labs, Rezifi; none in the Sheet), no tests/interviews, no prep notes. Digest sent (8 confirmations, 3 hackathons, 1 news). web_checks: Pramana, DiscoverDollar (pages unverified), Onsurity (503), Yamaha (no current posting found).
- Note: the cloud run's applied-ids file was rebuilt by hand (Live Applied by column is ~1000 rows); a digest that lists roles already applied means the file was incomplete.
- Detached HEAD: push with `git push origin HEAD:main`.

## 2026-12-12 (/apply, one role)
- 2 applications (Lever, Greenhouse; neither role in the Sheet). Board note added: Lever's resume parse now fills phone and company; Submit needed a coordinate click.

## 2026-12-12 (18:00 IST watcher run)
- Scan: 0 new, 0 closed, review list empty. Workday PAUSED by a Cloudflare challenge (curl) after the first request, so 66 Workday boards (+ Thoughtworks Greenhouse 404) errored: 67 errors; Workday roles were not refreshed this run. Not rerun.
- Sheet: no row changes. Inbox: Rubrik Winter Intern and CPD Winter Intern rejected 12 Dec (Live S324, S4); 6 application confirmations (CLO Virtual Fashion, EarnIn, Greenland, Infystent, SambaNova, Zenotalent; none in Sheet). Digest sent (updates only). Hackathons/news skipped (evening run).
- web_checks: athenahealth posting 410 gone; Quantbox page still shows an open form (unverified date). Others not checked.

## 2026-12-12 (evening, Workday scan from a member's machine)
- Full scan with `--workday all` locally: all 66 Workday boards read, 417 curl requests, no Cloudflare pause (the cloud watcher is still challenged; local runs get through). Run it with `.venv/Scripts/python` (system `python` here is <3.11, no `tomllib`), and set `PYTHONUTF8=1` for `sheet_rows.py` on Windows (cp1252 can't read `jobs.json`).
- 3 new rows: Cisco Software Engineer 2031618 and Citi Application Development Programmer Analyst (Python) 261013289 (both fit Sudhanshu and Abhinav), NVIDIA Power Architecture Engineer JR2031433 (Abhinav); Live 412-414. Target Apprentice - Technology R0000483032 not added (same role as the hand-added row 130).
- 11 set Closed (Live 80, 160, 217, 265, 296, 329, 404-408); Salesforce AMTS JR356580 back to Open (row 118). Changelog rows appended.
- Review list: 10 rejected (3+ years, hardware/lab, support). Thoughtworks Greenhouse still 404 (stale slug, several runs now).

## 2026-12-13 (08:00 IST watcher run)
- Workday PAUSED again (Cloudflare challenge at curl; 66 boards not scanned) plus Thoughtworks Greenhouse 404 (stale slug): 67 errors. Scan: 0 new, 0 closed, review list empty. No Sheet changes (Citi 261013289, row 414, still has empty Applied by, so the digest listed it).
- Inbox: 22 threads, 1 new (HackerRank Orchestrate marketing, ignored); no updates, no prep notes. Digest sent (1 role, 2 hackathons, 1 news). web_checks: Apple (404, already closed), AryaXAI (title only), Cornerstone (blank); Jar/Magi/Matrice are forms, not checked.
- Detached HEAD: push with `git push origin HEAD:main`.

## 2026-12-13 startup lead search from a member's machine
- Read-only search (nothing applied, no shared state written); the list stays in that member's `me/`. Coverage numbers: 330 ATS slugs probed (13 untracked boards with India roles, nearly all already handled), Wellfound ~1,190 India listings, YC India hiring directory (53), LinkedIn fresh-24h searches.
- Lessons: untracked ATS boards are nearly exhausted, so new supply is on Keka, Workable and Wellfound. Keka list pages for some tenants return 403 in Chrome. YC job pages carry the years field in the header ("Experience 3+ years"). Many web-search-found YC and Peerlist postings are already closed, so open each one before listing it.

## 2026-12-13 /apply (Lever)
- 1 application submitted (Lever staffing-style intern form). Board note added to boards.md.
- 2026-12-13: 1 more application (Keka form with required salary fields; board note in boards.md).

## 2026-12-13 startup apply run (Sudhanshu's machine)
- 14 startup applications sent (Wellfound, LinkedIn, Ashby, Internshala, Instahyre, company forms). None are Sheet rows, so the Sheet was not touched.
- Board findings added to `.claude/skills/apply/boards.md` (Work at a Startup weekly cap of 5, among others).
- The member's follow-up list is private, in `me/`.

## 2026-12-14 (08:00 IST watcher run)
- Workday PAUSED again (Cloudflare challenge at curl; 66 boards not scanned) plus Thoughtworks Greenhouse 404 (stale slug): 67 errors. Scan: 0 new, 0 closed. Review list: 4 Bosch roles rejected (embedded/Linux driver, 3-6 yrs). No Sheet changes.
- Inbox: 7 application confirmations (TrueFoundry, OakNorth, Weekday, Wisdom AI, SonicAI, Agentic Universe, Cliperact; none in Sheet), no tests/interviews, no prep notes. Digest sent (1 role: Cisco SE 2031618, row 413, Applied by still empty; 7 confirmations, 2 news; no hackathon fit). web_checks: Thermo Fisher, Siemens EDA, Toprankers, Kapture CX, Harman (all gone/already closed); Yamaha no current posting.
- Note: the digest's applied-ids file must include every Live row with Sudhanshu in Applied by (Hevo, ION, Graviton, Qualcomm 3094028, Cisco 2027309/2026331 were wrongly listed until added).

## 2026-12-14 (18:00 IST watcher run)
- Workday PAUSED again (Cloudflare challenge at curl; 66 boards not scanned) plus Thoughtworks Greenhouse 404 (stale slug); Microsoft 429 on the first scan. Scan: 1 new (Qualcomm Engineer - Audio DSP, Abhinav only; Live row 415), 0 closed. Review list: Qualcomm Linux Audio Device Drivers rejected, Qualcomm Associate Engineer 3098178 ok (already in Sheet row). Changelog row appended.
- Inbox: 27 threads, all already handled; no updates, no prep notes. Digest not sent (nothing new; applied-ids file needed Hevo, ION, Graviton, Qualcomm 3094028, Cisco 2027309/2026331 again). Hackathons/news skipped (evening run).
- web_checks: Intentwise gone (already closed); SymphonyAI 403, Epsilon/LinkedIn 429, Oracle not fetched.
- Detached HEAD: push with `git push origin HEAD:main`.

## 2026-12-14 (Workday scan from a member's machine)
- Full scan `--workday all` locally: **Workday PAUSED by a Cloudflare challenge (curl) after 105 requests**, so ~15 of 66
  Workday boards were read and 51 errored (plus Thoughtworks Greenhouse 404). Local runs are now challenged too, not only
  the cloud watcher. Not rerun.
- Scan: 2 new (PayPal Software Engineer - Back End R0139457 and Backend R0139459, Bangalore/Chennai, both members;
  Live 416-417; JD asks 1+ years), 1 closed (Salesforce AMTS JR356580, Live 118 set Closed again). Review list empty.
  3 Changelog rows. No inbox, digest or web checks this run.
- /apply on a Zomato SmartRecruiters link: skipped (posting from 2016 on the old `Zomato1` account). Eternal's careers page
  says it takes applications only through employee referrals; noted in boards.md and companies.json.

## 2026-12-15 (08:00 IST watcher run)
- Workday PAUSED again (Cloudflare challenge at curl after 1 request; 66 boards not scanned) plus Thoughtworks Greenhouse 404 (stale slug): 67 errors. Scan: 1 new (PayPal Software Engineer, iOS, fits Sudhanshu + Abhinav; added to Live row 418, Changelog row appended), 0 closed, review list empty. Second scan skipped.
- Inbox: 27 threads from the queries, all already handled; no updates, no prep notes. Digest sent (3 PayPal roles, 3 hackathons: Syntax Hacks 2026, HACKRISE'26, AI Agent Innovation Challenge; no news: searches gave only aggregator/old items). web_checks not rotated this run (skipped).
- Applied lists built with a temporary TEXTJOIN formula in Changelog!H1:H2 (cleared). Detached HEAD: push with `git push origin HEAD:main`.


## 2026-12-15 /apply on insiderOne (Sudhanshu's machine)
- insiderOne search "insiderone" (46 pages, 1,091 roles, all one company "insiderOne AI"): 7 applied on page 1 (Java, ML x4, Java Full Stack x2); 2 FDE roles were already in. insiderOne caps applications to one company at 10 per 24 h, so ~223 other tech-titled roles are waiting. Board notes in boards.md.

## 2026-12-15 (18:00 IST watcher run) - Workday blocked by Cloudflare again
- **Workday PAUSED after 1 request ("Cloudflare challenge (curl)")**: 66 Workday boards not scanned, plus Thoughtworks Greenhouse 404; 126 other boards fine. Not rerun on purpose. Workday roles were not seen this run.
- Scan: 2 new (Amex Data Engineer I, Qualcomm Associate Engineer, both Abhinav only; Live rows 402-403), Akamai Software Engineer (reviewed ok, 6+ months; fits both; row 401), Nielsen AI/ML Data Scientist I (row 371) set Closed. Review list: 14 rejected (Bosch x10, Qualcomm x3, NetApp 5+ yrs).
- Inbox: 27 threads (application confirmations from small companies/Wellfound/Unstop, Rubrik rejections, HackerRank Orchestrate marketing), all already handled; no updates; no prep notes. Digest sent (Akamai). Hackathons/news and web_checks skipped (evening run).
- Applied-ids built with temporary TEXTJOIN formulas in Changelog!H1:H2 (cleared). Detached HEAD: push with `git push origin HEAD:main`.
## 2026-12-15 /apply (Sudhanshu): Akamai Software Engineer 4756 (Live 401) applied; Oracle notes in boards.md.

## 2026-12-15 Priority hackathons in the digest
- `scripts/events.py` now reads HackerRank's contest list (`/rest/contests/upcoming`: live and upcoming
  contests, Orchestrate rounds included). New `team.toml` member option `priority_event_hosts` (regexes on
  source/host/name; Sudhanshu: `hackerrank`) marks events `priority`: not capped per source, and re-listed
  once when they start within 2 days (key `<key>#soon`).
- `scripts/digest.py`: priority events get a "Priority hackathons" block at the top (HTML and text),
  lead the subject ("PRIORITY HACKATHON: ...") and are never cut by MAX_EVENTS. The scan-jobs watcher
  step 8 passes them through. Note HackerRank's `visible` flag is false even for live public contests; don't filter on it.

## 2026-12-15 More hackathon sources and a watch calendar
- `scripts/events.py` also reads HackerEarth (public extension feed: only a few featured challenges) and Luma
  (`api.lu.ma/discover`, queries hackathon/buildathon/orchestrate; kept when the name says hackathon/buildathon and the
  event is in India by country or Asia/Kolkata time zone, or is a HackerRank Orchestrate; Luma's location data is poor,
  many events have no city).
- `data/event_calendar.json`: Flipkart GRiD, HackOn with Amazon, Walmart Sparkathon and the Razorpay AI Buildathon with
  reminder windows (MM-DD) taken from their 2025/2026 editions. One `priority` reminder per year per entry
  (key `calendar:<id>:<year>`), skipped when a scanned listing already matches. Dates move: verify on the official page
  and edit the file. Razorpay's page shows no end date or graduation years, so its entry says to check both.

## 2026-12-16 /apply on a micro1 link
- Applied to 1 role (micro1 Software Engineer - Backend, contractor). Board notes added to `.claude/skills/apply/boards.md` (micro1 section: required Q7, hidden file input, AI interview after submit).

## 2026-12-16 LinkedIn Easy Apply sweep
- Four Easy Apply applications and two Internshala applications sent for the person on this machine (plus micro1 earlier), nine postings read and skipped on pay, years or degree, one blocked on an answer (AWS on an Internshala form). Details are in the private apply log.
- `APPLY_LIST.md` has a new "16 Dec sweep" section. Note that file is tracked in git (unlike `me/`).
- New LinkedIn notes in `.claude/skills/apply/boards.md` (number fields, off-screen card refs, saved resume copy).
- LinkedIn's Easy Apply results for software intern roles are exhausted for the past week; the next round should use company career pages or Wellfound.

## 2026-12-16 (08:00 IST watcher run) - Workday Cloudflare-blocked
- **Workday blocked**: curl hit a Cloudflare challenge on the first request and Workday paused for the whole run (66 boards skipped; not rerun). Other boards read; microsoft HTTP 429, thoughtworks Greenhouse 404 (board gone, fix or remove its `ats`).
- Scan: 0 new, 2 closed (PayPal Software Engineer - Back End / - Backend, Live rows 416-417 set Closed). 3 Oracle review roles rejected (IC2/IC3, 3+ yrs).
- Inbox: 27 threads already handled; 2 new (HackerRank RL Gym registration, Naukri marketing) marked handled, no events. No prep notes. Digest sent (2 priority hackathons, 5 hackathons; news: searches gave only aggregator/old items, none picked).
- web_checks: UBS (no results), Walmart (nothing listed), Zycus AI Intern (Mumbai, still open) rotated; Goldman 500, Yamaha 503, Uber redirected. Yamaha WebSearch: only old listings.
- Applied lists via temporary TEXTJOIN formulas in Changelog!H1:H2 (cleared). Detached HEAD: push with `git push origin HEAD:main`.

## 2026-12-16 (18:00 IST watcher run) - Workday Cloudflare-blocked
- Workday PAUSED after 1 request (Cloudflare challenge at curl; 66 boards skipped, not rerun); Microsoft HTTP 429, Thoughtworks Greenhouse 404 (stale slug). 68 errors.
- Scan: 1 new (Snowflake Cloud DevOps Engineer, Abhinav only; Live row 419), Akamai Software Engineer 4756 (row 401) set Closed; Amazon SDE I 10580013 and a Bosch embedded role were already closed. Review list: Bosch Android Mobile App Developer and AWS DevOps Support rejected.
- Inbox: 11 threads from the queries, all already handled; no updates, no prep notes. Digest not sent (nothing new for Sudhanshu). Hackathons/news and web_checks skipped (evening run).
- Detached HEAD possible: push with `git push origin HEAD:main`.

## 2026-12-16 /apply on insiderOne, Jaipur roles (Sudhanshu's machine)
- insiderOne AI lists 37 roles in Jaipur. 10 applied today (the 10-per-24 h cap), 2 were already in, 8 tech roles wait for the next window, 17 non-SDE roles held. Board notes (city search, JS apply flow, pipeline page) in boards.md.
- Later the same evening: insiderOne-wide run over the India Software + AI/ML lists (1,453 roles). 29 more applications at the three
  companies that hire on insiderOne directly (HyperQuark, TISH Labs, Priberry; each capped at 10 a day). Other companies route to Unstop
  or their own sites; most of those need a finished degree. Board notes updated.

## 2026-12-16 (evening) LinkedIn Easy Apply by city (Sudhanshu's machine)
- Jaipur, then Gurgaon/NCR, then remote India: 11 Easy Apply applications sent, about 40 postings read and skipped (years asked, unpaid,
  finished degree required, a ₹5k stipend shown only inside the form). Details in the private apply log.
- City searches in LinkedIn's new jobs UI need the city in the keywords (old location and experience filters are dropped); bulk-fetching
  posting pages got HTTP 429. Both are in boards.md.

## 2026-12-17 (08:00 IST watcher run) - Workday Cloudflare-blocked again
- Workday PAUSED after 1 request (Cloudflare challenge at curl; 66 boards skipped, not rerun). Other errors: microsoft HTTP 429, jpmorgan HTTP 302, thoughtworks Greenhouse 404 (stale slug).
- Scan: 1 new (Oracle Application Solution Developer 1 ohcm:oracle:352828, Bengaluru, fits Sudhanshu + Abhinav; reviewed ok; already in Live), 0 closed. NetApp IT Infrastructure rejected. No Sheet rows needed.
- Inbox: Digitals AI Inc application confirmed (not in Sheet); 11 other threads already handled. Prep note: micro1 AI interview 17 Dec 19:03 IST. Digest sent (interview card, 1 confirmation, 5 hackathons; news: only aggregator/old results). web_checks not rotated.
- Applied lists via temporary TEXTJOIN formulas in Changelog!H1:H2 (cleared). Detached HEAD: push with `git push origin HEAD:main`.

## 2026-12-17 (18:00 IST watcher run) - Workday Cloudflare-blocked
- Workday PAUSED (Cloudflare challenge at curl; 66 boards skipped, not rerun). Other errors: jpmorgan HTTP 302, thoughtworks Greenhouse 404 (stale slug). 68 errors in all.
- Scan: 2 new (PayPal Software Engineer, iOS fits Sudhanshu + Abhinav, Qualcomm Engineer Abhinav only; Live rows 420-421), 3 set Closed (Rubrik UI Winter Intern 362, Qualcomm Associate Engineer 403, Snowflake Cloud DevOps 419). Pure Storage Devops Engineer rejected. 5 Changelog rows.
- Inbox: Akamai SE 4756 confirmed (Live S401 = Applied 15 Dec); 4 other threads handled, no events. No prep notes. Digest sent (micro1 interview card, PayPal, 1 confirmation, 4 hackathons; news: only aggregator/old results). Hackathons were picked although this was the evening run, because the run fired at 12:32 UTC.
- Applied lists via temporary TEXTJOIN formulas in Changelog!H1:H4 (cleared). Detached HEAD possible: push with `git push origin HEAD:main`.

## 2026-12-18 (08:00 IST watcher run) - Workday Cloudflare-blocked
- Workday PAUSED (Cloudflare challenge at curl; 66 boards skipped, not rerun). Other errors: rippling HTTP 403, jpmorgan HTTP 302, amd URLError, thoughtworks Greenhouse 404 (stale slug). 70 errors in all.
- Scan: 1 new (Amex AI Engineer I ohcm:amex:26017692, fits Sudhanshu + Abhinav; Live row 422, Changelog row appended), 0 closed, review list empty.
- Inbox: 3 threads (Digitals AI, HackerRank RL Gym, Naukri marketing), all already handled; no updates, no prep notes. Digest sent (Amex, 4 Unstop hackathons, 1 news: Business Today layoffs piece). web_checks not rotated (skipped).
- Applied-ids file built by hand from known applied rows (Hevo x2, ION, Graviton, Qualcomm 3094028, Cisco 2027309/2026331). Detached HEAD: push with `git push origin HEAD:main`.

## 2026-12-18 (18:00 IST watcher run) - Workday Cloudflare-blocked
- Workday PAUSED (Cloudflare challenge at curl; 66 boards skipped, not rerun). Other errors: rippling HTTP 403, oracle timeout, jpmorgan HTTP 302, amd URLError, thoughtworks Greenhouse 404 (stale slug). 71 errors in all.
- Scan: 8 new, 4 added to the Sheet (Live rows 431-433: Amex Data Engineer I (Abhinav), NetApp SE, PayPal SE; Backup row 11: IBM Associate System Engineer (Abhinav)); the other 4 were already in Live. 4 gone (Hevo Associate SDE Intern row 24 set Closed; Rubrik UI Winter Intern, Qualcomm Associate Engineer, Snowflake DevOps already Closed). Qualcomm IP Physical Design rejected. 5 Changelog rows.
- Inbox: 3 threads from the queries, all already handled; no updates, no prep notes. Digest sent (7 roles). Hackathons/news skipped (evening run); web_checks not rotated.
- Applied-by list via temporary TEXTJOIN formulas in Changelog!H1:H2 (cleared). Detached HEAD: push with `git push origin HEAD:main`.

## 2026-12-19 (08:00 IST watcher run) - Workday blocked by Cloudflare
- **Workday PAUSED**: Cloudflare challenge on curl after 2 requests; 66 Workday boards not scanned (70 errors in all, none from other boards). Second scan.py skipped on purpose.
- Scan: 2 new (Oracle Application Solution Developer 1 ohcm:oracle:352828, Rubrik CPD Winter Intern gh:rubrik:8166537; both fit Sudhanshu + Abhinav and were already in Live). 0 closed, review list empty. No Sheet rows needed.
- Inbox: 4 threads, only a HackerRank Orchestrate thank-you read (ignored); Digitals AI Workable application confirmation (16 Dec, not in Sheet) already seen. No prep notes. Digest sent (3 roles, 3 hackathons; news: only aggregator results, none picked). web_checks not rotated.
- Applied-ids built with a temporary TEXTJOIN formula in Changelog!H1:H2 (cleared).

## 2026-12-19 (18:00 IST watcher run) - Workday Cloudflare-blocked
- Workday PAUSED (Cloudflare challenge at curl; 66 boards skipped, not rerun). Other errors: microsoft HTTP 429, rippling HTTP 403, amd URLError, thoughtworks Greenhouse 404 (stale slug). 70 errors in all.
- Scan: 0 new, 1 closed (PayPal Software Engineer, Android R0139456, Live row 410 set Closed, Changelog row added). Review list empty.
- Inbox: 2 threads (HackerRank Orchestrate thank-you, Digitals AI confirmation), both already handled; no updates, no prep notes. Digest not sent: its 5 roles were all already applied (Rubrik CPD intern, ION, Graviton, Cisco 2027309, Hevo). Hackathons/news and web_checks skipped (evening run).

## 2026-12-20 (08:00 IST watcher run) - Workday Cloudflare-blocked
- Workday PAUSED (Cloudflare challenge at curl; 66 boards skipped, not rerun). Other errors: rippling HTTP 403, amd URLError, thoughtworks Greenhouse 404 (stale slug). 69 errors in all.
- Scan: 1 new (PayPal Software Engineer, Android R0139456, reopened; Live row 410 set back to Open). Review list empty.
- Inbox: AI Accountant (Workable) Intern-Engineering application confirmed (not in Sheet); other threads handled. No prep notes. Digest sent (1 confirmation, 5 hackathons; news: only aggregator results, none picked). web_checks not rotated (skipped).
- Applied-ids via temporary TEXTJOIN in Changelog!H1 (cleared).

## 2026-12-20 (18:00 IST watcher run) - Workday blocked by Cloudflare
- **Workday paused after 1 curl request ("Cloudflare challenge (curl)")**: all 66 Workday boards skipped; also Rippling HTTP 403, AMD URLError, Thoughtworks Greenhouse 404 (board gone, fix or remove). Second scan.py not run on purpose. Scan: 0 new, 0 closed, review list empty. No Sheet changes.
- Inbox: 2 threads (Workable "AI Accountant" intern confirmation, HackerRank Orchestrate thanks), triage passed neither; nothing recorded. No prep notes. Digest skipped: without a reliable applied list it lists 5 roles all already applied in the Sheet. Hackathons/news and web_checks skipped (evening run).

## 2026-12-21 (08:00 IST watcher run) - Workday Cloudflare-blocked
- Workday PAUSED (Cloudflare challenge at curl; 66 boards skipped, not rerun). Other errors: rippling HTTP 403, amd URLError, thoughtworks Greenhouse 404 (stale slug). 69 errors in all. Scan: 0 new, 0 closed, review list empty. No Sheet rows needed.
- Inbox: Amex SWE I 26015127 rejected (Live S289 = "Rejected 21 Dec"); Wellfound confirmations ThreeArrow and Dobbe AI (not in Sheet); HackerRank year-in-review ignored. No prep notes. Digest sent (1 rejection, 2 confirmations, 3 hackathons; news: only aggregator/old results, none picked). Yamaha: WebSearch found only old listings. web_checks not rotated.
- Applied lists via temporary TEXTJOIN formulas in Changelog!H1:H3 (to be cleared).

## 2026-12-21 (18:00 IST watcher run) - Workday Cloudflare-blocked
- Workday PAUSED after 1 curl request (Cloudflare challenge); 66 boards skipped, not rerun. Other errors: microsoft HTTP 429, rippling HTTP 403, amd URLError, thoughtworks Greenhouse 404 (stale slug). 70 errors in all.
- Scan: 3 new (Amazon System Development Engineer, Global Logistics x3, Abhinav only; Live rows 434-436), 4 gone (Stripe New Grad row 395, Oracle Application Solution Developer 1 row 394, Google SWE Security/Privacy row 411 set Closed; IBM Associate System Engineer has no row). Review list: Qualcomm GPU kernel driver, Sprinto Forward Deployment, ixigo Backend (2-3 yrs) rejected.
- Inbox: 6 threads, all already handled, no updates; no prep notes. Digest sent (1 role: Qualcomm Associate Agentic Application Developer; the other 5 roles were already applied, excluded by hand). Hackathons/news and web_checks skipped (evening run).

## 2026-12-21 (Naukri applying, Sudhanshu's machine)
- Applied via Naukri (Pune, remote, Bengaluru, Mumbai, Gurugram, Noida searched; experience=0): 4 applications (Inquis Research Labs, Sataware Technologies, Amlgo Labs via its own careers form, Ivy Homes). About 12 skipped or held: most fresher listings want a finished degree, a 2022-2026 batch, or sit below the pay floors.
- Board notes for Naukri added to `.claude/skills/apply/boards.md`: chat-style apply panel, type-then-Save (Enter can send a truncated answer), `fetch()` of job pages is blocked, "Apply on company site" opens the employer's form in a new tab.
- Naukri profile filled to about half; DOB, class X/XII and languages still needed from the person.

## 2026-12-22 (08:00 IST watcher run) - Workday worked
- **Workday scan worked**: 66 boards, 376 requests via curl, no Cloudflare pause (the first scan took ~45 min in the background). Errors: rippling HTTP 403, amd URLError, thoughtworks Greenhouse 404 (stale slug). Second scan.py cheap.
- Scan: 3 new (Philips Apprentice Software Intern and Motorola AI Native Experience Design Intern fit Sudhanshu + Abhinav; Zebra Data engineer 1 already in Sheet) plus Visa SW Engineer (6-24 months) approved from review; Live rows 437-439 added. 10 set Closed (Live rows 208, 284, 290, 299, 346, 358, 423, 425, 430, 432), 13 Changelog rows. Review list: 16 rejected (NVIDIA x3, Cisco x4, Target x2, HPE x3, Morgan Stanley, Bosch, Motorola designer, State Street), Visa ok.
- Inbox: Naukri applications (Inquis Research Labs) recorded as applied; Amex SWE I rejection, Wellfound x2, HackerRank and Workable mails already handled. No prep notes. Digest sent (3 roles, 1 confirmation, 1 priority hackathon BharatCode, 6 hackathons; news: only aggregator/old results). Yamaha: WebSearch found only old listings. web_checks not rotated.
- Applied lists via temporary TEXTJOIN formulas in Changelog!H1:H2 (cleared).

## 2026-12-22 (18:00 IST watcher run) - Workday Cloudflare-blocked
- Workday PAUSED after 51 requests (Cloudflare challenge at curl); remaining Workday boards skipped, not rerun. Other errors: rippling HTTP 403, amd URLError, thoughtworks Greenhouse 404 (stale slug). 59 errors in all.
- Scan: 3 new (PayPal ML/AI Intern and Software Engineer Back End fit Sudhanshu + Abhinav; PayPal Cyber Security Intern Abhinav only); 5 gone. Sheet: Live rows 440-445 added (those 3 plus 3 Cisco roles from 8 Dec that had no row: Cloud Engineer x2, Software Engineer 2032521), 6 set Closed (rows 59, 85, 86, 372, 398, 433), 12 Changelog rows. Review list empty.
- Inbox: 7 threads, 1 new (Naukri marketing alert, handled); no updates, no prep notes. Digest sent (2 PayPal roles). Hackathons/news and web_checks skipped (evening run).
- Applied lists read from the Live tab saved to a file and filtered with Python (no helper formulas needed). Detached HEAD: push with `git push origin HEAD:main`.

## 2026-12-22 /apply (Sudhanshu's machine)
- 1 applied: PayPal Machine Learning, AI Intern R0139940 (Eightfold), from a link; Live row 444 (added by the 18:00 watcher after the submit) marked Applied by = Sudhanshu. Eightfold PayPal form notes added to boards.md (India block, phone code list, Today button).

## 2026-12-23 Naukri + Wellfound run (Sudhanshu's machine)
- 13 applied (7 Naukri, 6 Wellfound), none from the Sheet. Naukri shows a one-time profile questionnaire (role, headline) on the first Apply after a profile gap, then Apply must be clicked again.
- Wellfound role pages carry listing data (min years, pay, location) in `__NEXT_DATA__`; years in the posting text often exceed the listed minimum, so read the posting before sending.

## 2026-12-23 (08:00 IST watcher run) - Workday Cloudflare-blocked
- Workday PAUSED (Cloudflare challenge at curl; ~66 boards skipped, not rerun). Other errors: rippling HTTP 403, amd URLError, thoughtworks Greenhouse 404 (stale slug). 13 errors in all. The first scan was killed by a worker restart and rerun.
- Scan: 1 new (PayPal Software Engineer R0139731, Chennai, fits Sudhanshu + Abhinav; Live row 446), 3 gone (Cisco Data Engineer row 371, Cisco Software Engineer row 386, Philips Apprentice Software Intern row 438 set Closed). Review list: S&P Software Engineer (needs Impact Graduate rotation), Lowe's Software Engineer (2+ yrs), Equifax Data Engineer (2+ yrs) rejected.
- Inbox: Wellfound confirmations Neubizz, Save8, ExtraCompass recorded (not in Sheet); HackerRank Orchestrate Feb'27 and Naukri marketing ignored; Amex rejection and others already handled. No prep notes. Digest sent (1 role, 3 confirmations, 1 priority hackathon Orchestrate Feb'27, 4 hackathons, 1 news: Business Today layoffs roundup). Yamaha: WebSearch found only old listings. web_checks not rotated (WebFetch unavailable).
- Applied-by list via temporary TEXTJOIN formulas in Changelog!H1:H2 (cleared).

## 2026-12-23 (18:00 IST watcher run) - Workday paused by Cloudflare
- **Workday PAUSED**: curl hit a Cloudflare challenge after 53 requests; 57 Workday boards skipped (rest of the run not retried on purpose). Other errors: Rippling HTTP 403, AMD URLError, Thoughtworks Greenhouse 404 (board gone; fix or remove its `ats`).
- Scan: 2 new (Google Data and AI Engineer added to Live row 447, fits Sudhanshu + Abhinav; IBM Associate System Engineer already in Backup), 2 closed (PayPal ML Engineer Fraud row 328, PayPal Software Engineer Android row 410 set Closed). Nielsen Android Engineer MTS 2/3 rejected. Second scan.py skipped.
- Inbox: 12 threads, 1 new (Naukri marketing, handled); no status changes, no prep notes. Digest sent (Google role). Hackathons/news and web_checks skipped (evening run).
- Applied-ids built with a temporary TEXTJOIN formula in Changelog!H1:H2 (cleared). Detached HEAD: push with `git push origin HEAD:main`.

## 2026-12-24 (08:00 IST watcher run) - Workday worked
- **Workday scan worked**: 66 boards, 348 requests via curl, no pause (first scan ~38 min in the background). Other errors: Rippling HTTP 403, AMD URLError, Thoughtworks Greenhouse 404 (stale slug); Microsoft 429 and JPMorgan 302 on the rescan.
- Scan: 2 new (Google API Management Engineer, Abhinav only; PayPal Software Engineer R0139641 fits Sudhanshu + Abhinav; Live rows 448-449), 6 set Closed (Cisco SE row 345, Amex Data Engineer I 402, Amex AI Engineer I 422, PTC Python x2 426-427, PayPal Back End 445), 7 Changelog rows. Review list: 9 rejected (Cisco security x2, Intel ServiceNow, eBay physical security, BlackRock x2, State Street, Citi Java x2).
- Inbox: Stripe SE Intern rejected (Live S7 = "Rejected 23 Dec"); Naukri digest recorded as other; rest already handled. No prep notes. Digest sent (1 role, Stripe rejection, 1 online hackathon; other Devfolio picks were in-person college events, dropped; news: only aggregator/old results). Yamaha: WebSearch found only old listings. web_checks not rotated.
- Slip fixed: I cleared Live!H1 (Location header) by mistake and restored it right away. Applied lists via temporary TEXTJOIN in Changelog!H1:H2 (cleared).

## 2026-12-24 (18:00 IST watcher run) - Workday paused by Cloudflare
- **Workday PAUSED after 56 curl requests (Cloudflare challenge)**; remaining Workday boards skipped, not rerun. Other errors: Microsoft HTTP 429, Rippling HTTP 403, JPMorgan HTTP 302, AMD URLError, Thoughtworks Greenhouse 404 (stale slug). 61 errors in all.
- Scan: 0 new, 1 closed (Visa SW Engineer REF084471W, Live row 278 set Closed, 1 Changelog row). Review list empty. Second scan.py skipped on purpose.
- Inbox: Rubrik Software Engineer (UI) Winter Intern rejected (Live S362 = "Rejected 24 Dec"); Mastercard SE I R-294544 position filled (Live S215 = "Closed 24 Dec"); Naukri, Wellfound and HackerRank mails already known. No prep notes. Digest sent (2 application updates; applied list read from Live rows 2-26). Hackathons/news and web_checks skipped (evening run).

## 2026-12-24 (19:11 IST, Workday-only scan from a member's machine)
- **All 66 Workday boards read**, 337 curl requests at the 6 s gap, 0 errors, no Cloudflare pause (~40 min in the background with
  `.venv/Scripts/python -u scripts/scan.py --only <all Workday ids>`). It covers the boards the 18:00 cloud run missed. The second pass cost 0 requests.
- 2 added: Cisco Software Engineer (004) 2034667 (Live 450; "no prior professional experience required", approved from the review list) and
  Cisco Software Engineer 2034672 (Live 451; 1-4 years with a bachelor's). 1 reopened: Mastercard Software Engineer R-290463 (Live 166, closed
  since 21 Oct). 0 closed. 3 Changelog rows.
- No inbox, digest or web checks. `last_scan.json` holds Workday results only until the next full scan.

## 2026-12-25 (08:00 IST watcher run) - Workday worked
- **Workday scan worked**: 66 boards, 326 requests via curl, no pause (~37 min in the background; log is empty until it ends). Errors: Rippling HTTP 403, JPMorgan HTTP 302, AMD URLError, Thoughtworks Greenhouse 404 (stale slug).
- Scan: 0 new, 2 gone (Mastercard Software Engineer R-290463 Live 166 and Motorola AI Native Experience Design Intern Live 437 set Closed). Review list: Microsoft Software Engineering IC4 rejected (4+ yrs). No rows added.
- Inbox: 11 threads, all already handled, no updates; no prep notes. Digest sent (2 Cisco roles, 2 hackathons: Honda SOZO, CrackleHacks). News: only aggregator/old results, none picked. Yamaha: WebSearch found only old listings. web_checks not rotated.
- Applied-by list read from the saved Live read (E and N columns) with Python.

## 2026-12-25 (18:00 IST watcher run) - Workday paused by Cloudflare
- **Workday PAUSED after 12 curl requests (Cloudflare challenge)**; 66 Workday boards skipped, not rerun. Other errors: Microsoft HTTP 429, Rippling HTTP 403, JPMorgan HTTP 302, AMD URLError, Thoughtworks Greenhouse 404 (stale slug).
- Scan: 0 new, 2 closed (Amex Data Engineer I Live 431 and PayPal Software Engineer R0139641 Live 449 set Closed, 2 Changelog rows). Review list empty.
- Inbox: 11 threads, all already handled; no updates, no prep notes. Digest not sent: its 5 roles (Rubrik CPD intern, ION, Graviton, Cisco 2027309, Hevo) are all already applied. Hackathons/news and web_checks skipped (evening run).

## 2026-12-26 (08:00 IST watcher run) - Workday worked
- **Workday scan worked**: 66 boards, 326 requests via curl, no pause (~37 min in the background). Errors: Rippling HTTP 403, JPMorgan HTTP 302, AMD URLError, Thoughtworks Greenhouse 404 (stale slug).
- Scan: 1 new (PayPal Software Engineer R0139641 reopened; Live row 449 set Open, 1 Changelog row), 0 closed, review list empty. No rows added. Second scan.py skipped.
- Inbox: Stripe Software Engineer, New Grad rejected 25 Dec (no Sheet row; recorded); other 12 threads already handled or marketing. No prep notes. Digest sent (Stripe decision, 3 hackathons: India AI Fest 2027, NeuroAI, Learn AR with SPECS). News: only aggregator/old results, none picked. web_checks not rotated.

## 2026-12-26 (18:00 IST watcher run) - Workday paused by Cloudflare
- **Workday PAUSED after 54 curl requests (Cloudflare challenge)**; remaining Workday boards skipped, not rerun. Other errors: Rippling HTTP 403, JPMorgan HTTP 302, AMD URLError, Thoughtworks Greenhouse 404 (stale slug). 60 errors in all.
- Scan: 0 new, 0 closed, review list empty; no Sheet changes needed. Second scan.py skipped.
- Inbox: 6 threads (Rubrik and Mastercard rejections, Stripe x2, Naukri x2), all already handled; no prep notes. Digest not sent (nothing new). Hackathons/news and web_checks skipped (evening run).

## 2026-12-27 (08:00 IST watcher run) - Workday worked
- **Workday scan worked**: 66 boards, 326 requests via curl, no pause (~35 min in the background). Errors: Rippling HTTP 403, JPMorgan HTTP 302, AMD URLError, Thoughtworks Greenhouse 404 (stale slug).
- Scan: 0 new, 0 closed, review list empty; no Sheet changes needed.
- Inbox: 4 threads (Rubrik and Mastercard rejections, Naukri x2), all already handled; no prep notes. Digest sent (1 hackathon: Hack The New Year 2027; the 5 role candidates were all already applied, so excluded via an applied-ids file). News: only aggregator results, none picked. Yamaha: WebSearch found only old listings. web_checks not rotated.

## 2026-12-27 (18:00 IST watcher run) - Workday paused by Cloudflare
- **Workday PAUSED (Cloudflare challenge)**; Workday boards skipped, not rerun. Other errors: Microsoft HTTP 429, Enterpret HTTP 429, Rippling HTTP 403, AMD URLError, Thoughtworks Greenhouse 404 (stale slug). 61 errors in all.
- Scan: 0 new, 0 closed, review list empty; no Sheet changes needed. Second scan.py skipped on purpose.
- Inbox: 4 threads (Rubrik and Mastercard rejections, Naukri x2), all already handled; no prep notes. Digest not sent (nothing new). Hackathons/news and web_checks skipped (evening run).

## 2026-12-27
- Placement drive search: Bank of America's India campus roles are on Workday site `lateral-ba_continuum` (tenant `ghr`),
  but `data/companies.json` scans `Lateral-US`, and its careers link 404s. Not yet changed.
- /apply: 1 BofA campus application submitted; BofA Workday form notes added to boards.md. Capgemini Exceller 2027 closed 26 Dec.
- Fixed: `bank-of-america` now scans Workday site `lateral-ba_continuum` (dry run: 1 match, "Software Engineer",
  Mumbai + 5 locations). The next scan adds its row; when it does, add `Sudhanshu` to `Applied by` (applied 27 Dec).
- Source note: jobsnet.in 2027-batch cards are often stale (3 of 3 checked on 27 Dec were closed); open the company page before suggesting one.

## 2026-12-28 night /apply run (one member's machine)
- 45 applications (40 insiderOne verified-profile, 2 Wellfound, 2 Internshala, 1 Naukri), none from the Sheet, so no Sheet cells changed.
- Board notes for Wellfound listing data and insiderOne batch apply added to `boards.md`.

## 2026-12-28 (08:00 IST watcher run) - Workday paused by Cloudflare
- **Workday PAUSED after 236 curl requests (Cloudflare challenge)**; remaining Workday boards skipped, not rerun. Other errors: Rippling HTTP 403, JPMorgan HTTP 302, AMD URLError, Thoughtworks Greenhouse 404 (stale slug). 18 errors in all.
- Scan: 1 new (Bank of America Software Engineer, wd:ghr:26045561, fits Sudhanshu + Abhinav; Live row 452 + 1 Changelog row). **Sudhanshu applied to it on 27 Dec, but the cloud run never edits Applied by, so cell E452 is still empty: add `Sudhanshu`.** 0 closed, review list empty.
- Inbox: Antino (Wellfound) application confirmed, recorded (not in Sheet); Rubrik and Mastercard rejections and Naukri mails already handled. No prep notes. Digest sent (1 confirmation, 6 hackathons); the 6 role candidates were all already applied, excluded via an applied-ids file. News: only aggregator/old results. Yamaha: WebSearch found only old listings. web_checks not rotated.

## 2026-12-28 (18:00 IST watcher run) - Workday paused by Cloudflare
- **Workday PAUSED after 30 curl requests (Cloudflare challenge)**; remaining Workday boards skipped, not rerun. Other errors: Rippling HTTP 403, AMD URLError, Enterpret Greenhouse 404 (board slug stale), Thoughtworks Greenhouse 404 (stale slug). 66 errors in all.
- Scan: 2 new (Oracle Application Software Engineer 1, ohcm:oracle:354416, fits Sudhanshu + Abhinav, priority company: Live row 453; IBM Associate System Engineer 151132, Abhinav only: Backup row 12), 2 closed (Netradyne Database Engineer Live 178 and IBM 149979 Backup 11 set Closed, 4 Changelog rows). Review list empty. Second scan.py skipped.
- Inbox: 2 threads (Naukri marketing recorded, Antino confirmation already handled); no updates, no prep notes. Digest sent (Oracle priority role). Hackathons/news and web_checks skipped (evening run).
- Bank of America row 452 (wd:ghr:26045561): E452 still looked empty in the Applied-by read; Sudhanshu applied 27 Dec, cell not touched by the cloud run.

## 2026-12-28 /apply on a single link
- 1 application submitted (Ashby, a role not on the Sheet).

## 2026-12-29 (08:00 IST watcher run) - Workday worked
- **Workday scan worked**: 66 boards, 336 requests via curl, no pause (~45 min in the background). Errors: Rippling HTTP 403, Enterpret Greenhouse 404 (stale slug), AMD URLError, Thoughtworks Greenhouse 404 (stale slug).
- Scan: 1 new (KLA Engineer, Software & Systems, wd:kla:2644973, fits Sudhanshu + Abhinav; Live row 454), 4 gone (PayPal Software Engineer R0139731 row 446 and R0139641 row 449, Bank of America Software Engineer row 452 (Sudhanshu applied 27 Dec; E452 still unmarked, cloud run never edits Applied by) and IBM 151132 Backup row 12 set Closed; 5 Changelog rows). Review list: Harness FDE (US), HPE Software Developer and Cloud/SDN (2-4 yrs), eBay MTS2 Platform Security rejected.
- Inbox: Interview Kickstart (Intern - Agentic AI) and Shades Of Web (Junior AI Engineer, via Naukri) applications recorded (not in Sheet); Antino, Stripe and Naukri mails already handled. No prep notes. Digest sent (KLA, 2 confirmations, 4 hackathons, 1 news). Yamaha: WebSearch found only old listings. web_checks not rotated.

## 2026-12-28 lablab.ai hackathons reader fixed
- lablab.ai now redirects to starfieldlabs.ai (Starfield Labs), so `events.py` had been finding nothing there. It now reads the new list page and each open event page; 2 open hackathons on 28 Dec.

## 2026-12-29 night /apply-run (one member's machine)
- New skill `/apply-run [minutes]`: timed application run (Sheet first, then drives, startups, boards).
- 12 applications sent (LinkedIn Easy Apply and Internshala). One member asked that Oracle be left for a referral.
- Unstop had no open software placement drive worth applying to tonight.

## 2026-12-29 (18:00 IST watcher run) - Workday paused by Cloudflare
- **Workday PAUSED (Cloudflare challenge)**; Workday boards skipped, not rerun. Other errors: Microsoft HTTP 429, Rippling HTTP 403, AMD URLError, Thoughtworks Greenhouse 404 (stale slug). 56 errors in all.
- Scan: 4 new (Amex Analyst-Data Science (Gen AI) 26018044 and Qualcomm Associate Engineer 3099800, both Abhinav only: Live rows 455-456; Salesforce MTS Backend JR350272 reopened, Live row 206 set Open; IBM Associate System Engineer 151132 reopened, Backup row 12 set Open; 4 Changelog rows). 0 closed, review list empty.
- Inbox: HackerRank Orchestrate badge mail (marketing) recorded as ignore; Interview Kickstart, Naukri, Wellfound/Antino mails already handled. No prep notes. Digest not sent: its 5 roles are all already applied. Hackathons/news and web_checks skipped (evening run).

## 2026-12-30 night /apply-run (one member's machine)
- 46 applications (40 insiderOne verified-profile, 3 LinkedIn Easy Apply, 2 Internshala, 1 Wellfound), none from the Sheet, so no Sheet cells changed.
- New insiderOne / LinkedIn / Internshala notes in `boards.md`.

## 2026-12-30 /apply-run 2 (01:28-01:53, one member)
24 applications (Instahyre 13, Internshala 6, Wellfound 4, LinkedIn 1). No Sheet rows touched.
Instahyre's years=0 search is the fastest source found; details in boards.md.

## 2026-12-30 (08:00 IST watcher run) - Workday paused by Cloudflare
- **Workday PAUSED (Cloudflare challenge)**; Workday boards skipped, not rerun. Other errors: Rippling HTTP 403, AMD URLError, Thoughtworks Greenhouse 404 (stale slug). 54 errors in all. Second scan.py skipped.
- Scan: 0 new, 3 gone (Salesforce MTS Backend JR350272 Live 206, PayPal Software Engineer, iOS R0139494 Live 418 and IBM Associate System Engineer 151132 Backup 12 set Closed; 3 Changelog rows). Review list empty.
- Inbox: Wellfound confirmations for TechOrCoffee, Commenda, Manufex and a Naukri apply ack (Beta Consulting) recorded (not in Sheet); no tests or interviews, no prep notes. Digest sent (4 confirmations, 6 hackathons); its 5 role candidates were all already applied. News: only aggregator/old results, none picked. Yamaha: WebSearch found only old listings. web_checks not rotated.

## 2026-12-30 (18:00 IST watcher run) - Workday paused by Cloudflare
- **Workday PAUSED after 9 curl requests (Cloudflare challenge)**; Workday boards skipped, not rerun. Other errors: Rippling HTTP 403, AMD URLError, Thoughtworks Greenhouse 404 (stale slug). 69 errors in all. Second scan.py skipped.
- Scan: 2 new (PayPal Software Engineer - Fullstack R0139728, Chennai, fits Sudhanshu + Abhinav: Live row 457 + 1 Changelog row; PayPal Software Engineer, iOS R0139494 reopened, Live row 418 set Open), 0 closed, review list empty.
- Inbox: 10 threads, all already handled, no updates, no prep notes. Digest sent (PayPal Fullstack only; 5 other candidates excluded as already applied by checking their Applied by cells). Hackathons/news and web_checks skipped (evening run).

## 2026-12-31 (08:00 IST watcher run) - Workday paused by Cloudflare
- **Workday PAUSED after 77 curl requests (Cloudflare challenge)**; Workday boards skipped, not rerun. Other errors: Rippling HTTP 403, AMD URLError, Thoughtworks Greenhouse 404 (stale slug). 55 errors in all. Second scan.py skipped.
- Scan: 0 new, 3 gone (PayPal Software Engineer, iOS R0139495 Live 420, ML/AI Intern R0139940 Live 444 and Cyber Security Intern R0139912 Live 443 set Closed; 3 Changelog rows). Review list: Cisco Data Engineer (7 yrs) and 2 Cisco Software Engineer AI/ML (proven prior delivery) rejected.
- Inbox: 11 threads; only a Naukri marketing mail was new (ignored); Wellfound, Naukri apply acks, Interview Kickstart, HackerRank badge already handled. No tests or interviews, no prep notes. Digest sent (4 hackathons). News: only aggregator/old results, none picked. Yamaha: WebSearch found only old listings. web_checks not rotated.

## 2026-12-31 (18:00 IST watcher run) - Workday paused by Cloudflare
- **Workday PAUSED (Cloudflare challenge)**; Workday boards skipped, not rerun. Other errors: Rippling HTTP 403, AMD URLError, Thoughtworks Greenhouse 404 (stale slug). 69 errors in all. Second scan.py skipped.
- Scan: 0 new, 3 gone (Hevo Associate SDE Live 308, PayPal Software Engineer, iOS R0139494 Live 418 and Oracle Application Software Engineer 1 Live 453 set Closed; 3 Changelog rows). Review list empty.
- Inbox: 11 threads; Mastercard Software Engineer position closed (recorded, job_id null, Status cells unchanged); Naukri, Wellfound, Interview Kickstart, HackerRank mails already known or marketing. No tests or interviews, no prep notes. Digest sent (1 decision). Hackathons/news and web_checks skipped (evening run).

## 2027-01-01 (08:00 IST watcher run) - Workday paused by Cloudflare late
- **Workday PAUSED after 311 curl requests (Cloudflare challenge)**; the remaining Workday boards (e.g. Citi, Autodesk) were skipped, not rerun. Other errors: Rippling HTTP 403, AMD URLError, Thoughtworks Greenhouse 404 (stale slug). Second scan.py skipped.
- Scan: 4 new on Live rows 459-462 (Equifax Software Engineer I x2, LSEG Software Engineer, Philips Intern - Software developer; all fit Sudhanshu + Abhinav), 7 Live rows set Closed (Qualcomm 323, 369, 397, 456; Red Hat 428, 429; Visa 439; eBay not in Sheet), 10 Changelog rows. Review list: LSEG Engineer (Salesforce, 3-5 yrs) rejected; NVIDIA, Intel and Broadcom roles left unjudged (jd.py returned nothing).
- Inbox: Naukri apply ack for Indus Valley Partners (Associate Solutions Engineer) recorded, not in Sheet; Mastercard, Wellfound, Interview Kickstart, HackerRank mails already handled. No tests or interviews, no prep notes. Digest sent (3 roles, priority Razorpay hackathon, 4 hackathons). News: only aggregator/old results, none picked. Yamaha: WebSearch found only old listings. web_checks not rotated.
- Applied-ids built with temporary TEXTJOIN formulas in Changelog!H1:H2 (cleared). Detached HEAD: push with `git push origin HEAD:main`.

## 2027-01-01 (18:00 IST watcher run) - Workday paused by Cloudflare
- **Workday PAUSED after 31 curl requests (Cloudflare challenge)**; Workday boards skipped, not rerun. Other errors: Rippling HTTP 403, AMD URLError, Thoughtworks Greenhouse 404 (stale slug). 65 errors in all. Second scan.py skipped.
- Scan: 1 new (Qualcomm Engineer- Modem Test, Abhinav only: Live row 458 + 1 Changelog row), 0 closed. Review list: NVIDIA Platform Software Engineer - Factory (5+ yrs) rejected.
- Inbox: Philips Intern - Software developer 594774 application confirmed (Live S463 = Applied 1 Jan); Mastercard closed, HackerRank badge, Naukri and Wellfound mails already handled or marketing; Unstop hackathon registration ignored. No tests or interviews, no prep notes. Digest sent (Equifax SE I; Philips confirmation). Hackathons/news and web_checks skipped (evening run).
- Applied-ids built with temporary TEXTJOIN formulas in Changelog!H1:H2 (cleared). Detached HEAD: push with `git push origin HEAD:main`.

## 2027-01-02 (08:00 IST watcher run) - Workday scan worked again
- Workday scanned fully (66 boards, 310 curl requests, no Cloudflare pause); ~30 min scan. Other errors: Microsoft HTTP 429 (first scan only), Rippling HTTP 403, AMD URLError, Thoughtworks Greenhouse 404 (stale slug). Second scan clean.
- Scan: 0 new, 1 gone (Philips Intern - Software developer 594774, Live row 463 set Closed; 1 Changelog row). Review list: Intel Data Quality and Governance and Broadcom R&D Engineer Software (System Test) rejected.
- Inbox: Naukri 31-job bulk apply ack (1 Jan) recorded, not in Sheet; Philips, Mastercard, HackerRank, Wellfound mails already handled. No tests or interviews, no prep notes. Digest sent (1 confirmation, 4 hackathons). News: only aggregator results, none picked. Yamaha: WebSearch found only old listings. web_checks not rotated.
- Applied-ids built with temporary TEXTJOIN formulas in Changelog!H1:H2 (cleared). Detached HEAD: push with `git push origin HEAD:main`.

## 2027-01-02 (18:00 IST watcher run) - Workday paused by Cloudflare
- **Workday PAUSED after 43 curl requests (Cloudflare challenge)**; remaining Workday boards skipped, not rerun. Other errors: Microsoft HTTP 429, Rippling HTTP 403, AMD URLError, Thoughtworks and Enterpret Greenhouse 404 (stale slugs). 62 errors in all. Second scan.py skipped.
- Scan: 0 new, 0 closed, review list empty. No Sheet rows to add.
- Inbox: Lyzr (Senior Core Platform Engineer) and Drivetrain (Engineering Intern) application confirmations recorded, not in Sheet; Philips, Mastercard, Naukri, Unstop mails already handled or marketing. No tests or interviews, no prep notes. Digest sent (2 confirmations). Hackathons/news and web_checks skipped (evening run).
- Applied-ids built with temporary TEXTJOIN formulas in Changelog!H1:H2 (cleared). Detached HEAD: push with `git push origin HEAD:main`.
