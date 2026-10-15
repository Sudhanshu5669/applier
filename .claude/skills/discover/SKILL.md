---
name: discover
description: Find companies not yet in data/companies.json that hire entry-level engineers in India (including funded startups), probe their job boards, and queue them in the Sheet's New finds tab for approval. Use weekly or when someone asks to find more companies.
---

# Discover new companies

1. Read `data/companies.json` (ids and names) so you don't re-add anything.
2. Search the web (several queries in parallel) for, among others:
   - "2027 batch" / "new grad 2027" / "SDE 1 fresher" hiring in India this month
   - funded Indian startups hiring backend / GenAI engineers (Series A+, YC, recent rounds)
   - off-campus drives announced on company sites (not job-board reposts)
   Prefer the company's own careers page as the source; job-board copies are leads only.
3. For each new company (aim for 10–20 a run), `python3 scripts/probe.py "<name>"`.
   For Workday or Eightfold sites, read the careers page for the `myworkdayjobs.com` or
   `/api/pcsx` URL and fill `ats` by hand (see existing entries).
4. Add each to `data/companies.json` with `"status": "proposed"`, `segment`, `startup`,
   `tier` (0 unless a reliable public pay figure exists; cite it in `pay`), `tags`, `where`,
   `careers`, `ats` (or null), `notes`.
5. Run `python3 scripts/scan.py --only <new ids>` and add one row per company to the
   **New finds** tab: `Company | Why it fits | Open roles now | Pay | Careers page | Approve?`
   (`Approve?` is a Yes/No dropdown).
6. On later runs, companies marked `Approve? = Yes` lose `"status": "proposed"` (they join the
   daily scan); `No` ones get `"status": "rejected"`. Commit and push `data/`.
