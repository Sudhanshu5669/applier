#!/usr/bin/env python3
"""Turn scan state into rows for the shared Google Sheet.

    python3 scripts/sheet_rows.py --existing ids.txt --headers live_headers.json > rows.json
    python3 scripts/sheet_rows.py --all > rows.json        # every open role, for a fresh sheet

--existing is a file with the Job IDs already in the sheet (one per line, from the Live
and Backup tabs). --headers is a JSON list of the Live tab's header row as it is now; rows
come out in that order (unknown columns blank). Output JSON:
    {"headers": [...], "live": [[...]], "backup": [[...]], "closed_ids": [...],
     "changelog": [[...]], "watch": [[...]]}
Rows follow "headers" exactly. Columns are found by header name in the sheet, never by
position, because a member's resume column is added when they join.
"""

import argparse
import json
import re
import sys
import time
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

TIER_LABEL = {3: "₹35 LPA+ (reported)", 2: "₹20–35 LPA (reported)", 1: "₹12–20 LPA (reported)",
              0: "Not published", -1: "Under ₹12 LPA"}
TYPE_LABEL = {"intern": "Internship", "fulltime": "Full-time"}


def headers(people):
    return (["Company", "Role", "Pay", "Link", "Applied by", "Fits", "Type", "Location", "Posting"]
            + [f"Resume: {p}" for p in people] + ["Found on", "Notes", "Job ID"])


def same_url(url):
    """A link reduced to host and path, so tracking parameters don't hide a duplicate."""
    u = re.sub(r"^https?://(www\.)?", "", (url or "").strip().lower())
    return re.split(r"[?#]", u)[0].rstrip("/")


def same_title(title):
    return re.sub(r"[^a-z0-9]+", " ", (title or "").lower()).strip()


def reorder(row, ours, theirs):
    by_name = dict(zip(ours, row))
    return [by_name.get(h, "") for h in theirs]


def load():
    team = tomllib.loads((ROOT / "team.toml").read_text())
    companies = {c["id"]: c for c in json.loads((ROOT / "data" / "companies.json").read_text())}
    state_path = ROOT / "data" / "state" / "jobs.json"
    state = json.loads(state_path.read_text()) if state_path.exists() else {}
    manual = json.loads((ROOT / "data" / "manual_jobs.json").read_text())
    for j in manual:
        state.setdefault(j["id"], j)
    return team, companies, state


def row_for(j, c, members, people):
    fits = " + ".join(m["display"] for m in members if m["id"] in j.get("fits", {}))  # team order, as in Applied by
    why = "; ".join(sorted(set(j.get("fits", {}).values())))
    note = j.get("note") or (f"JD: {why}." if why and why != "no experience level stated" else "")
    if re.search(r"\bFTC\b|fixed[- ]term|\bcontract\b", j["title"], re.I):
        note = f"Fixed-term contract. {note}".strip()
    if c and c.get("pay") and c.get("tier", 0) != 0:
        note = f"{note} Pay: {c['pay']}".strip()
    return ([j["company"], j["title"], TIER_LABEL.get((c or {}).get("tier", 0), "Not published"), j["url"], "",
             fits, TYPE_LABEL.get(j.get("type"), ""), j.get("location", ""), "Open"]
            + ["" for _ in people] + [j.get("first_seen", ""), note, j["id"]])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--existing", help="file of Job IDs already in the sheet")
    ap.add_argument("--headers", help="JSON list: the Live tab's current header row")
    ap.add_argument("--all", action="store_true")
    a = ap.parse_args()
    if not a.existing and not a.all:
        sys.exit("pass --existing FILE or --all")

    team, companies, state = load()
    members = team["members"]
    people = team["sheet"].get("people") or [m["display"] for m in members]
    ours = headers(people)
    theirs = json.loads(Path(a.headers).read_text()) if a.headers else ours
    existing = set()
    if a.existing:
        existing = {l.strip() for l in Path(a.existing).read_text().splitlines() if l.strip()}

    live, backup, closed_ids, changelog = [], [], [], []
    today = time.strftime("%Y-%m-%d")
    open_companies = set()
    # A role added by hand (manual:...) and later found by the scanner has two Job IDs.
    # Skip the scanned copy when a row already in the sheet has the same link, or when a
    # hand-added row has the same company and title. (Scanned titles repeat legitimately:
    # Cisco posts several separate "Software Engineer" roles.)
    in_sheet = [state[i] for i in existing if i in state]
    seen_urls = {same_url(j.get("url")) for j in in_sheet} - {""}
    seen_titles = {(j.get("company_id"), same_title(j.get("title"))) for j in in_sheet if j["id"].startswith("manual:")}
    for jid, j in sorted(state.items(), key=lambda kv: (kv[1].get("company", ""), kv[1].get("title", ""))):
        c = companies.get(j.get("company_id"))
        if j.get("status") == "open":
            open_companies.add(j.get("company_id"))
        if j.get("status") == "closed":
            if jid in existing:
                closed_ids.append(jid)
                changelog.append([today, "Closed", j["company"], j["title"], j["url"]])
            continue
        if jid in existing or not j.get("fits"):
            continue
        if same_url(j.get("url")) in seen_urls or (j.get("company_id"), same_title(j.get("title"))) in seen_titles:
            continue
        seen_urls.add(same_url(j.get("url")))
        row = reorder(row_for(j, c, members, people), ours, theirs)
        (backup if c and c.get("segment") == "backup" else live).append(row)
        changelog.append([today, "Added", j["company"], j["title"], j["url"]])

    watch = []
    for c in sorted(companies.values(), key=lambda c: (-c.get("tier", 0), c["name"])):
        if c["id"] in open_companies:
            continue
        watch.append([c["name"], TIER_LABEL.get(c.get("tier", 0), "Not published"), c["careers"], c.get("where", ""),
                      "Backup" if c["segment"] == "backup" else ("Startup" if c.get("startup") else "Main"),
                      "Scanned daily" if c.get("ats") else "Check by hand", c.get("notes", "")])

    out = {"headers": theirs, "live": live, "backup": backup, "closed_ids": closed_ids,
           "changelog": changelog, "watch_headers": ["Company", "Pay", "Careers page", "Where", "Tier",
                                                     "How it's checked", "Notes"], "watch": watch}
    json.dump(out, sys.stdout, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
