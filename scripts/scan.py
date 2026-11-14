#!/usr/bin/env python3
"""Scan every company's job board for entry-level India roles that fit someone on the team.

    python3 scripts/scan.py                    # scan for all members, save state
    python3 scripts/scan.py --dry-run          # scan, save nothing
    python3 scripts/scan.py --only rubrik,stripe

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
"""

import argparse
import json
import re
import sys
import time
import tomllib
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


def judge(job, c, members, verdicts, reviewed=None):
    """Return {member_id: reason} for the members this job fits, plus a review flag.
    reviewed holds decisions made by reading a description by hand (data/state/reviewed.json)."""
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
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", help="comma-separated company ids")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    team = tomllib.loads((ROOT / "team.toml").read_text())
    members = team.get("members", [])
    companies = json.loads((ROOT / "data" / "companies.json").read_text())
    only = set(a.only.split(",")) if a.only else None
    # Companies from /discover stay out of the daily scan until approved in the New finds tab.
    targets = [c for c in companies
               if (c["id"] in only if only else c.get("status") not in ("proposed", "rejected"))
               and any(member_wants_company(m, c) for m in members)]
    scannable = [c for c in targets if c.get("ats")]
    unscanned = [c["id"] for c in targets if not c.get("ats")]

    state_path = STATE / "jobs.json"
    state = json.loads(state_path.read_text()) if state_path.exists() else {}
    verdict_path = STATE / "verdicts.json"
    verdicts = json.loads(verdict_path.read_text()) if verdict_path.exists() else {}
    reviewed_path = STATE / "reviewed.json"
    reviewed = json.loads(reviewed_path.read_text()) if reviewed_path.exists() else {}

    def run(c):
        try:
            jobs = ats.fetch(c["ats"])
        except Exception as e:  # noqa: BLE001 - one broken board must not stop the scan
            return c["id"], [], [], set(), str(e)[:200]
        kept, review = [], []
        for j in jobs:
            fits, needs_review = judge(j, c, members, verdicts, reviewed)
            j.pop("_desc", None)
            if fits:
                kept.append({**j, "company_id": c["id"], "company": c["name"], "fits": fits})
            elif needs_review:
                review.append({**j, "company_id": c["id"], "company": c["name"]})
        return c["id"], kept, review, {j["id"] for j in jobs}, None

    found, review, errors, posted = [], [], {}, set()
    with ThreadPoolExecutor(10) as pool:
        for cid, kept, rev, ids, err in pool.map(run, scannable):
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

    report = {"date": today, "new": new, "closed": closed, "open": open_now, "review": review,
              "errors": errors, "unscanned": unscanned}
    if not a.dry_run:
        STATE.mkdir(parents=True, exist_ok=True)
        state_path.write_text(json.dumps(state, indent=1, ensure_ascii=False))
        verdict_path.write_text(json.dumps(verdicts, indent=0, ensure_ascii=False))
        (STATE / "last_scan.json").write_text(json.dumps(report, indent=1, ensure_ascii=False))

    print(f"{len(scannable)} boards scanned, {len(errors)} errors, {len(unscanned)} companies without a board")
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
