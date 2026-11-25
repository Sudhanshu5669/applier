#!/usr/bin/env python3
"""Scan every company's job board for entry-level India roles that fit someone on the team.

    python3 scripts/scan.py                    # scan for all members, save state
    python3 scripts/scan.py --dry-run          # scan, save nothing
    python3 scripts/scan.py --only rubrik,stripe
    python3 scripts/scan.py --workday auto     # only half the Workday boards (morning/evening, see below)

A title that names a level (intern, new grad, SDE-1, 2027...) is kept. A plain engineering
title ("Software Engineer - Cloud") is kept only if its description asks for at most one
year of experience or says new grad. Interns and new-grad roles are also dropped when the
description names a graduating batch that isn't the member's.

Writes data/state/jobs.json (every matching job ever seen; first/last seen; open/closed;
which members it fits) and data/state/last_scan.json:
    {"new": [...], "closed": [...], "open": [...], "review": [...], "errors": {...}, "unscanned": [...]}
"review" holds plain titles whose description gave no experience level; judge those by hand
and record each decision in data/state/reviewed.json ({job id: {"verdict": "ok" | "reject",
"why": "...", "date": "YYYY-MM-DD"}}). Reviewed jobs never return to "review"; "ok" ones are
kept like any other match (and closed when the posting comes down). Add "title_ok": true to an
"ok" decision when the title is too vague for a member's title rules (Visa's plain "Intern") but
the description shows the role fits.
"unscanned" lists companies with no supported board; check those with WebFetch.

Workday (behind Cloudflare since 17 Nov 2026, which challenges Python's urllib but lets curl through;
see applier/ats.py) is read through curl from each board's jobs API, one request at a time, in its own
lane beside the other boards. Every Workday board is scanned each run (--workday all, the default).
--workday auto|am|pm|none scans half or none (auto: the morning half before 13:00 IST, the evening
half after); boards left out keep their roles as they are and are listed in last_scan.json
"workday_skipped".
"""

import argparse
import json
import re
import sys
import time
import tomllib
import zlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from applier import ats  # noqa: E402
from applier.filters import city_ok, classify, experience_verdict  # noqa: E402

STATE = ROOT / "data" / "state"
SOFTWARE_TITLE = (r"\b(software|sw|developer|programmer|devops|sre|site reliability|cloud|data engineer|machine learning|"
                  r"ml|ai|genai|llm|backend|back-end|frontend|front-end|full[- ]?stack|platform|compiler|kernel|"
                  r"security engineer|web|mobile|android|ios|sde|swe|application developer)\b")


def member_wants_company(m, c):
    if c["segment"] == "backup" and not m.get("include_backup", True):
        return False
    if c.get("startup") and not m.get("include_startups", True):
        return False
    return True


def workday_half(cid):
    """Stable split of the Workday boards into a morning and an evening half."""
    return "am" if zlib.crc32(cid.encode()) % 2 == 0 else "pm"


def judge(job, c, members, verdicts, reviewed=None):
    """Return {member_id: reason} for the members this job fits, plus a review flag.
    reviewed holds decisions made by reading a description by hand (data/state/reviewed.json).
    Sets job["_undescribed"] when a description was needed but the board rate-limited us:
    nothing is cached for it then, so the next run judges it again."""
    fits, review = {}, False
    text = None
    decision = (reviewed or {}).get(job["id"])
    # Chipmakers and manufacturers call every role "Engineer"; for them the title must name
    # software work.
    if c.get("software_titles_only") and not re.search(SOFTWARE_TITLE, job["title"].replace("_", " "), re.I):
        return fits, review
    for m in members:
        if not member_wants_company(m, c) or not city_ok(job["location"], m.get("exclude_cities", [])):
            continue
        level, kind = classify(job["title"], m, early=job.get("early", False))
        if decision:
            # "title_ok": the title is too vague for the member's title rules (Visa's plain "Intern"),
            # but the description shows the role is one they want.
            if decision["verdict"] == "ok" and level is None and decision.get("title_ok"):
                level, kind = "entry", "intern" if re.search(r"\bintern", job["title"], re.I) else "fulltime"
            if decision["verdict"] == "ok" and level is not None:
                job["type"] = kind
                fits[m["id"]] = decision.get("why", "reviewed by hand")
            continue
        if level is None:
            continue
        key = f"{job['id']}|{m.get('graduation_year')}"
        if key not in verdicts:
            if text is None:
                try:
                    text = ats.describe(c["ats"], job)
                except ats.FetchError as e:
                    if "HTTP 429" in str(e):
                        # Rate limited (Workday): judging blind would cache a wrong verdict for good.
                        job["_undescribed"] = True
                        return {}, False
                    text = ""
                except Exception:  # noqa: BLE001 - keep the job; judge it without a description
                    text = ""
            verdicts[key] = experience_verdict(text, m.get("graduation_year"))
        verdict, why = verdicts[key]
        if verdict == "reject":
            continue
        if level == "maybe" and verdict == "unclear":
            review = True
            continue
        job["type"] = kind
        fits[m["id"]] = why
    return fits, review


def main():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(errors="replace")  # a Windows console can't print every title
        except AttributeError:
            pass
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", help="comma-separated company ids")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--workday", choices=["auto", "am", "pm", "all", "none"], default="all",
                    help="which Workday boards to scan (auto: morning half before 13:00 IST, else evening half)")
    a = ap.parse_args()

    team = tomllib.loads((ROOT / "team.toml").read_text(encoding="utf-8"))
    members = team.get("members", [])
    companies = json.loads((ROOT / "data" / "companies.json").read_text(encoding="utf-8"))
    only = set(a.only.split(",")) if a.only else None
    # Companies from /discover stay out of the daily scan until approved in the New finds tab.
    targets = [c for c in companies
               if (c["id"] in only if only else c.get("status") not in ("proposed", "rejected"))
               and any(member_wants_company(m, c) for m in members)]
    scannable = [c for c in targets if c.get("ats")]
    unscanned = [c["id"] for c in targets if not c.get("ats")]
    half = a.workday
    if half == "auto":
        ist_hour = time.gmtime(time.time() + 5.5 * 3600).tm_hour
        half = "all" if only else ("am" if ist_hour < 13 else "pm")

    def is_wd(c):
        return c["ats"]["type"] == "workday"

    wd_skipped = [c["id"] for c in scannable
                  if is_wd(c) and half != "all" and (half == "none" or workday_half(c["id"]) != half)]
    scannable = [c for c in scannable if c["id"] not in wd_skipped]

    state_path = STATE / "jobs.json"
    state = json.loads(state_path.read_text(encoding="utf-8")) if state_path.exists() else {}
    verdict_path = STATE / "verdicts.json"
    verdicts = json.loads(verdict_path.read_text(encoding="utf-8")) if verdict_path.exists() else {}
    reviewed_path = STATE / "reviewed.json"
    reviewed = json.loads(reviewed_path.read_text(encoding="utf-8")) if reviewed_path.exists() else {}

    def run(c):
        try:
            jobs = ats.fetch(c["ats"])
        except Exception as e:  # noqa: BLE001 - one broken board must not stop the scan
            return c["id"], [], [], set(), str(e)[:200]
        kept, review = [], []
        for j in jobs:
            prev = state.get(j["id"])
            if j.get("_approx") and prev:
                # Sitemap titles are URL slugs; a job seen before keeps its real title and locations.
                j.update({k: prev[k] for k in ("title", "location", "posted") if prev.get(k)})
                j.pop("_approx")
            fits, needs_review = judge(j, c, members, verdicts, reviewed)
            j.pop("_desc", None)
            j.pop("_approx", None)
            if j.pop("_undescribed", False):
                if prev and prev.get("status") == "open" and prev.get("fits"):
                    kept.append({**prev, **j, "fits": prev["fits"]})  # unchanged until it can be read
                continue
            if fits:
                kept.append({**j, "company_id": c["id"], "company": c["name"], "fits": fits})
            elif needs_review:
                review.append({**j, "company_id": c["id"], "company": c["name"]})
        ids = {j["id"] for j in jobs}
        if is_wd(c) and ats.workday_partial(c["ats"]):
            # The listing may have left postings out (a sitemap, or a sweep at its cap), so an open
            # job missing from it is closed only when its own page says it is gone; if Workday
            # won't answer, the job stays as it was.
            for jid, rec in state.items():
                if rec.get("company_id") == c["id"] and rec.get("status") == "open" and jid not in ids:
                    if ats.workday_alive(c["ats"], rec) is not False:
                        ids.add(jid)
                        if rec.get("fits"):
                            kept.append(dict(rec))
        return c["id"], kept, review, ids, None

    found, review, errors, posted = [], [], {}, set()
    # Workday boards share one rate limit, so they run one at a time in their own lane.
    with ThreadPoolExecutor(10) as pool, ThreadPoolExecutor(1) as wd_lane:
        futures = [(wd_lane if is_wd(c) else pool).submit(run, c) for c in scannable]
        for f in futures:
            cid, kept, rev, ids, err = f.result()
            if err:
                errors[cid] = err
            found.extend(kept)
            review.extend(rev)
            posted |= ids

    today = time.strftime("%Y-%m-%d")
    scanned_ids = {c["id"] for c in scannable if c["id"] not in errors}
    new, open_now = [], []
    for j in found:
        prev = state.get(j["id"])
        rec = {**(prev or {}), **j, "last_seen": today, "status": "open"}
        rec.pop("closed_on", None)
        rec.setdefault("first_seen", today)
        if not prev or prev.get("status") == "closed":
            new.append(rec)
        state[j["id"]] = rec
        open_now.append(rec)

    seen_now = {j["id"] for j in found}
    closed = []
    for jid, rec in state.items():
        if rec.get("status") == "open" and jid not in seen_now and rec.get("company_id") in scanned_ids:
            if jid in posted:
                # Still posted but no longer matches (a filter got stricter): stop offering it,
                # but don't mark a row that is already in the Sheet as Closed.
                rec["fits"] = {}
                continue
            rec["status"] = "closed"
            rec["closed_on"] = today
            closed.append(rec)

    # Boards left for the other half's run: their open roles stand as they were.
    skipped = set(wd_skipped)
    open_now += [rec for rec in state.values() if rec.get("status") == "open" and rec.get("company_id") in skipped]

    report = {"date": today, "new": new, "closed": closed, "open": open_now, "review": review,
              "errors": errors, "unscanned": unscanned, "workday_skipped": wd_skipped}
    if not a.dry_run:
        STATE.mkdir(parents=True, exist_ok=True)
        state_path.write_text(json.dumps(state, indent=1, ensure_ascii=False), encoding="utf-8")
        verdict_path.write_text(json.dumps(verdicts, indent=0, ensure_ascii=False), encoding="utf-8")
        (STATE / "last_scan.json").write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")

    print(f"{len(scannable)} boards scanned, {len(errors)} errors, {len(unscanned)} companies without a board")
    wd = ats.workday_stats()
    wd_count = sum(1 for c in scannable if is_wd(c))
    print(f"Workday: {wd_count} boards this run ({half}), {len(wd_skipped)} left for the other run, "
          f"{wd['requests']} requests via {wd['client']}" + (f", PAUSED: {wd['paused']}" if wd["paused"] else ""))
    if wd["round_sitemaps"]:  # only boards set to "list": "sitemap"
        print(f"  Workday sitemaps with a round count, maybe cut short (drop \"list\": \"sitemap\" if so): "
              f"{', '.join(wd['round_sitemaps'])}")
    print(f"{len(open_now)} matching open roles: {len(new)} new, {len(closed)} closed; {len(review)} to review by hand")
    for j in sorted(new, key=lambda j: (j["company"], j["title"])):
        who = ",".join(j["fits"])
        print(f"  NEW  {j['company'][:20]:20} | {j['title'][:55]:55} | {j['location'][:28]:28} | {who}")
    for j in closed:
        print(f"  GONE {j['company'][:20]:20} | {j['title'][:55]}")
    for j in review:
        print(f"  ?    {j['company'][:20]:20} | {j['title'][:55]:55} | {j['location'][:28]}")
    down = [cid for cid, err in errors.items() if err.startswith(ats.DOWN_PREFIX)]
    if down:
        print(f"  DOWN {len(down)} boards are in a maintenance window or outage (their roles were left as they were): "
              f"{', '.join(down)}")
    for cid, err in errors.items():
        if cid not in down:
            print(f"  ERR  {cid}: {err}")


if __name__ == "__main__":
    main()
