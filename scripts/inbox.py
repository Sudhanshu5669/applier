#!/usr/bin/env python3
"""Track one member's applications from their own inbox, reading only hiring mail.

    python3 scripts/inbox.py queries --member sudhanshu --applied-companies names.txt > queries.json
    python3 scripts/inbox.py triage  --member sudhanshu threads.json      # which threads may be read
    python3 scripts/inbox.py record  --member sudhanshu record.json       # save what they said
    python3 scripts/inbox.py status  --member sudhanshu                   # statuses by Job ID, deadlines
    python3 scripts/inbox.py column  --member sudhanshu job_ids.txt       # values for a "Status: <Name>" column
    python3 scripts/inbox.py prep    --member sudhanshu                   # OAs/interviews still to research

Gmail is searched only with the queries this prints: senders on data/email_senders.json
(job boards and test platforms), company domains from data/companies.json with a hiring word
in the subject, and companies the member applied to named in the subject. Personal mail
providers are excluded in every query and blocked again by `triage`.

data/state/inbox.json keeps, per member: "threads" (Gmail thread id -> newest message id already
handled) and "messages" (one per email that changed an application: company, role, Job ID, stage,
dates and a short note). Never email text or links. One thread can hold several applications
(Amazon sends every status update in one thread), so stages are kept per message.
"""

import argparse
import functools
import json
import re
import sys
import time
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from sheet_rows import load  # noqa: E402

STATE = ROOT / "data" / "state" / "inbox.json"
SENDERS = json.loads((ROOT / "data" / "email_senders.json").read_text(encoding="utf-8"))

# Order matters: a later stage of the same application replaces an earlier one, never the reverse.
STAGES = ["applied", "oa", "oa_done", "interview", "offer", "rejected", "closed", "other", "ignore"]
RANK = {"applied": 1, "oa": 2, "oa_done": 3, "interview": 4, "offer": 5}
FINAL = {"offer", "rejected", "closed"}
CONFIRM = re.compile(r"thank(s| you) for (your )?(applying|application|your interest|submitting|your online submission)|"
                     r"(received|receipt of) your (job )?application|application (has been )?(submitted|received)|"
                     r"successfully submitted|acknowledg(e)?ment of (your )?application|we received your|in good hands", re.I)
# Account and reminder mail: nothing about where an application stands.
ROUTINE = re.compile(r"keep track of your application|welcome to .*careers|complete your application|"
                     r"is now live|you have registered for|for your job search", re.I)
IST = 19800
CHUNK = 60   # senders per Gmail query; ~2.5 KB queries work


def now_ist():
    return time.gmtime(time.time() + IST)


def today():
    return time.strftime("%Y-%m-%d", now_ist())


def read_state():
    return json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else {}


def write_state(s):
    STATE.write_text(json.dumps(s, indent=1, ensure_ascii=False), encoding="utf-8")


def id_date(gmail_id):
    """Gmail ids start with the time they were made, in ms: '1a18325c5b27d4ed' -> '2026-10-28'."""
    try:
        return time.strftime("%Y-%m-%d", time.gmtime((int(gmail_id, 16) >> 20) / 1000 + IST))
    except (TypeError, ValueError):
        return ""


def domain_of(sender):
    m = re.search(r"@([\w.-]+)", sender or "")
    return (m.group(1) if m else sender or "").lower().strip(".>")


def under(domain, roots):
    return any(domain == r or domain.endswith("." + r) for r in roots)


def registrable(host):
    """careers.cisco.com -> cisco.com; thejobcompany.co.in -> thejobcompany.co.in."""
    parts = host.lower().split(".")
    n = 3 if len(parts) > 2 and parts[-2] in ("co", "com", "org", "net", "ac") and len(parts[-1]) == 2 else 2
    return ".".join(parts[-n:])


@functools.cache
def company_domains():
    ats = SENDERS["platforms"] + SENDERS["keyword_platforms"] + SENDERS["not_company_hosts"]
    ats_hosts = ("greenhouse", "lever.co", "myworkday", "ashbyhq", "smartrecruiters", "eightfold", "oraclecloud")
    out = set()
    for c in json.loads((ROOT / "data" / "companies.json").read_text(encoding="utf-8")):
        out.update(d.lower() for d in c.get("email_domains", []))
        host = urllib.parse.urlparse(c.get("careers") or "").hostname or ""
        if host and not any(a in host for a in ats_hosts) and not under(host, ats):
            out.add(registrable(host))
    return tuple(sorted(out - set(SENDERS["personal"])))


def any_of(words):
    return " OR ".join(f'"{w}"' if " " in w or "-" in w else w for w in words)


def since(member_state):
    checked = member_state.get("checked")
    t = time.mktime(time.strptime(checked, "%Y-%m-%d")) - 3 * 86400 if checked else time.time() - 30 * 86400
    return time.strftime("%Y/%m/%d", time.localtime(t))


def queries(member, applied_companies):
    st = read_state().get(member, {})
    after = f"after:{since(st)}"
    no_personal = f"-from:({any_of(SENDERS['personal'] + SENDERS['exclude'])})"
    hiring = f"subject:({any_of(SENDERS['hiring_words'])})"
    not_hiring = f"-subject:({any_of(SENDERS['not_hiring_words'])})"
    out = []
    p = SENDERS["platforms"]
    for i in range(0, len(p), CHUNK):
        out.append({"group": "A", "query": f"{after} from:({any_of(p[i:i + CHUNK])}) {no_personal}"})
    k = SENDERS["keyword_platforms"] + list(company_domains())
    for i in range(0, len(k), CHUNK):
        out.append({"group": "B", "query": f"{after} from:({any_of(k[i:i + CHUNK])}) {hiring} {not_hiring} {no_personal}"})
    names = sorted({re.sub(r"\s*\(.*?\)", "", n).strip() for n in applied_companies if n.strip()})
    for i in range(0, len(names), 45):
        quoted = " OR ".join(f'"{n}"' for n in names[i:i + 45])
        out.append({"group": "C", "query": f"{after} {hiring} subject:({quoted}) {not_hiring} {no_personal}"})
    return out


def allowed(t, names):
    """None if this thread may be read, else why not."""
    d = domain_of(t.get("sender"))
    subj = t.get("subject") or ""
    addr = re.search(r"[\w.+-]+@[\w.-]+", t.get("sender") or "")
    if under(d, SENDERS["personal"]) or under(d, SENDERS["exclude"]) or (addr and addr.group(0).lower() in SENDERS["exclude"]):
        return "personal or excluded sender"
    if under(d, SENDERS["platforms"]):
        return None
    hiring = re.search(r"\b(" + "|".join(map(re.escape, SENDERS["hiring_words"])) + r")", subj, re.I)
    not_hiring = re.search(r"\b(" + "|".join(map(re.escape, SENDERS["not_hiring_words"])) + r")\b", subj, re.I)
    if not hiring or not_hiring:
        return "subject is not about hiring"
    if under(d, SENDERS["keyword_platforms"]) or under(d, company_domains()):
        return None
    if t.get("group") == "C" and any(re.search(r"\b" + re.escape(n) + r"\b", subj, re.I) for n in names):
        return None
    return "sender not on the list"


def triage(member, threads, names):
    seen = read_state().get(member, {}).get("threads", {})
    out = {"read": [], "confirm": [], "routine": [], "seen": 0, "blocked": []}
    threads = list({t["id"]: t for t in threads}.values())   # the query groups overlap
    for t in threads:
        t.setdefault("last_message", t["id"])
        t["date"] = t.get("date") or id_date(t["last_message"])
        why = allowed(t, names)
        if why:
            out["blocked"].append({"id": t["id"], "sender_domain": domain_of(t.get("sender")), "why": why})
        elif seen.get(t["id"]) == t.get("last_message"):
            out["seen"] += 1
        elif ROUTINE.search(t.get("subject") or ""):
            out["routine"].append({"id": t["id"], "last_message": t["last_message"]})
        elif CONFIRM.search(t.get("subject") or ""):
            out["confirm"].append(t)
        else:
            out["read"].append(t)
    return out


def record(member, rec):
    """rec = {"threads": {thread id: newest message id handled}, "events": [one per email that matters]}."""
    _, _, jobs = load()
    s = read_state()
    mine = s.setdefault(member, {})
    mine.setdefault("threads", {}).update(rec.get("threads", {}))
    msgs = mine.setdefault("messages", {})
    for e in rec.get("events", []):
        if e.get("stage") not in STAGES:
            sys.exit(f"bad stage {e.get('stage')!r} for message {e.get('message')}; use one of {STAGES}")
        if e.get("job_id") and e["job_id"] not in jobs:
            print(f"warning: unknown job id {e['job_id']} (message {e['message']}); kept without it")
            e["job_id"] = None
        key = e.get("message") or e["thread"]
        old = msgs.get(key, {})
        new = {"thread": e["thread"], "date": e.get("date") or id_date(key) or today(),
               "company": e.get("company", ""), "role": e.get("role", ""), "job_id": e.get("job_id"),
               "stage": e["stage"], "due": e.get("due"),
               "detail": re.sub(r"https?://\S+", "", e.get("detail") or "").strip()[:100]}
        changed = (old.get("stage"), old.get("due")) != (new["stage"], new["due"])
        new["emailed"] = old.get("emailed", False) and not changed
        new["prepped"] = old.get("prepped", False)
        msgs[key] = new
    mine["checked"] = today()
    write_state(s)
    print(f"recorded {len(rec.get('events', []))} emails from {len(rec.get('threads', {}))} threads for {member} "
          f"({len(msgs)} known)")


def short_day(d):
    """'2026-11-02 23:59' -> '2 Nov, 23:59'."""
    try:
        t = time.strptime(d[:10], "%Y-%m-%d")
    except (TypeError, ValueError):
        return d or ""
    out = f"{t.tm_mday} {time.strftime('%b', t)}"
    return out + (f", {d[11:16]}" if len(d) >= 16 else "")


def due_ts(d):
    """Seconds since epoch (IST wall clock) of a 'YYYY-MM-DD[ HH:MM]' due date; end of day if no time."""
    try:
        t = time.strptime(d[:16], "%Y-%m-%d %H:%M") if len(d) >= 16 else time.strptime(d[:10] + " 23:59", "%Y-%m-%d %H:%M")
    except (TypeError, ValueError):
        return None
    return time.mktime(t)


def now_ts():
    return time.mktime(now_ist())


def applications(member):
    """Fold every thread into one current stage per application (Job ID, else company + role)."""
    apps = {}
    msgs = read_state().get(member, {}).get("messages", {})
    for mid, t in sorted(msgs.items(), key=lambda kv: (kv[1].get("date", ""), kv[0])):
        if t["stage"] in ("other", "ignore"):
            continue
        key = t.get("job_id") or (t["company"].lower(), re.sub(r"\W+", " ", (t.get("role") or "").lower()).strip())
        cur = apps.get(key)
        if cur and cur["stage"] in FINAL and t["stage"] not in FINAL:
            continue
        if cur and t["stage"] not in FINAL and RANK.get(t["stage"], 0) < RANK.get(cur["stage"], 0):
            continue
        apps[key] = dict(t, message=mid)
    return apps


def label(a):
    s, d, due = a["stage"], short_day(a.get("date")), short_day(a.get("due"))
    return {"applied": f"Applied {d}", "oa": f"OA due {due}" if due else f"OA invite {d}",
            "oa_done": f"OA done {d}", "interview": f"Interview {due}" if due else f"Interview invite {d}",
            "offer": f"Offer {d}", "rejected": f"Rejected {d}", "closed": f"Position closed {d}"}[s]


def upcoming(member):
    """OAs and interviews still ahead, soonest first, with hours left."""
    out = []
    for a in applications(member).values():
        if a["stage"] not in ("oa", "interview"):
            continue
        ts = due_ts(a.get("due") or "")
        if ts is None:
            fresh = time.time() - time.mktime(time.strptime(a["date"], "%Y-%m-%d")) < 14 * 86400
            if fresh:
                out.append(dict(a, hours=None))
        elif ts > now_ts():
            out.append(dict(a, hours=int((ts - now_ts()) // 3600)))
    return sorted(out, key=lambda a: (a["hours"] is None, a["hours"] or 0))


def status(member):
    apps = applications(member)
    return {"by_job": {k: label(a) for k, a in apps.items() if isinstance(k, str)},
            "no_job": [{"company": a["company"], "role": a["role"], "status": label(a)}
                       for k, a in apps.items() if not isinstance(k, str)],
            "upcoming": [{"company": a["company"], "role": a["role"], "stage": a["stage"],
                          "due": a.get("due"), "hours_left": a["hours"], "thread": a["thread"],
                          "message": a["message"]}
                         for a in upcoming(member)]}


def column(member, ids):
    """One value per Sheet row (Job IDs in row order, from row 2): its status, or None to leave the cell alone."""
    by_job = status(member)["by_job"]
    return [[by_job.get(i.strip())] for i in ids]


def to_prep(member):
    return [{"message": a["message"], "thread": a["thread"], "company": a["company"], "role": a["role"], "job_id": a.get("job_id"),
             "stage": a["stage"], "due": a.get("due"), "detail": a.get("detail", "")}
            for a in upcoming(member) if not a.get("prepped")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["queries", "triage", "record", "status", "column", "prep"])
    ap.add_argument("file", nargs="?")
    ap.add_argument("--member", required=True)
    ap.add_argument("--applied-companies", help="file of company names the member applied to, one per line")
    a = ap.parse_args()
    names = []
    if a.applied_companies:
        names = Path(a.applied_companies).read_text(encoding="utf-8").splitlines()
    if a.cmd == "queries":
        out = queries(a.member, names)
    elif a.cmd == "triage":
        out = triage(a.member, json.loads(Path(a.file).read_text(encoding="utf-8")), names)
    elif a.cmd == "record":
        return record(a.member, json.loads(Path(a.file).read_text(encoding="utf-8")))
    elif a.cmd == "status":
        out = status(a.member)
    elif a.cmd == "column":
        out = column(a.member, Path(a.file).read_text(encoding="utf-8").splitlines())
    else:
        out = to_prep(a.member)
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
