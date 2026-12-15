#!/usr/bin/env python3
"""List open hackathons a member could join, for the email digest.

    python3 scripts/events.py --member sudhanshu > events.json

Reads HackerRank, lablab.ai, Devpost, Devfolio and Unstop (stdlib only). Keeps events that are online or
in India, still taking registrations or submissions for at least a day, and not emailed to this
member before (data/state/events_seen.json, written by `digest.py --sent`). Prints a JSON list,
soonest deadline first; the watcher picks the few worth emailing and says why in one line.

Priority events (team.toml `priority_event_hosts`, regexes on source/host/name; Sudhanshu: HackerRank)
get `"priority": true`. They skip the per-source cap, and one that hasn't started is listed a second
time when it is within 2 days of starting (key `<key>#soon`), so a sign-up isn't missed.
A source that fails is listed under "errors" and skipped.
"""

import argparse
import html
import json
import re
import sys
import time
import tomllib
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SEEN = ROOT / "data" / "state" / "events_seen.json"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36"
PER_SOURCE = 15   # Unstop alone lists ~200 college hackathons; keep the mix
MONTHS = {m: i for i, m in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split(), 1)}


def get(url, data=None):
    req = urllib.request.Request(url, data=json.dumps(data).encode() if data else None,
                                 headers={"User-Agent": UA, "Accept": "application/json, text/html",
                                          **({"Content-Type": "application/json"} if data else {})})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def text(s, n=220):
    s = html.unescape(re.sub(r"<[^>]+>", " ", (s or "").replace("\\n", " ")))  # lablab double-escapes newlines
    s = re.sub(r"\s+", " ", s).strip()
    return s if len(s) <= n else s[:n - 1].rsplit(" ", 1)[0] + "…"


def day(iso):
    return (iso or "")[:10]


def unjson(s):
    try:
        return json.loads(f'"{s}"')
    except ValueError:
        return s


def period_end(s):
    """Devpost's 'Aug 26 - Oct 30, 2026' or 'Oct 01 - 30, 2026' -> '2026-10-30'."""
    m = re.search(r"(?:([A-Za-z]{3})\w* )?(\d{1,2}), (\d{4})\s*$", s or "")
    if not m:
        return ""
    mon = m.group(1) or (re.findall(r"[A-Za-z]{3}", s) or [""])[-1]
    return f"{m.group(3)}-{MONTHS.get(mon.lower(), 0):02d}-{int(m.group(2)):02d}" if mon.lower() in MONTHS else ""


def lablab():
    page = get("https://lablab.ai/ai-hackathons").replace('\\"', '"')
    out = []
    for m in re.finditer(r'\{"id":"\w+","name":"((?:[^"\\]|\\.)*)","orderIndex".*?"description":"((?:[^"\\]|\\.)*)"'
                         r'.*?"endAt":"([^"]+)","startAt":"([^"]+)".*?"slug":"([^"]+)"', page):
        name, desc, end, start, slug = m.groups()
        out.append({"key": f"lablab:{slug}", "source": "lablab.ai", "name": unjson(name), "host": "lablab.ai",
                    "url": f"https://lablab.ai/ai-hackathons/{slug}", "mode": "Online",
                    "starts": day(start), "deadline": day(end), "prize": "", "themes": ["AI"],
                    "about": text(unjson(desc))})
    return list({e["key"]: e for e in out}.values())


def devpost():
    out = []
    for p in range(1, 5):
        d = json.loads(get(f"https://devpost.com/api/hackathons?status[]=open&status[]=upcoming&page={p}"))
        for h in d.get("hackathons", []):
            where = (h.get("displayed_location") or {}).get("location", "")
            if where != "Online" and "India" not in where:
                continue
            if h.get("invite_only"):
                continue
            out.append({"key": f"devpost:{h['id']}", "source": "Devpost", "name": h["title"],
                        "host": h.get("organization_name") or "", "url": h["url"], "mode": where,
                        "starts": "", "deadline": period_end(h.get("submission_period_dates", "")),
                        "left": h.get("time_left_to_submission", ""),
                        "prize": text(h.get("prize_amount", ""), 40),
                        "themes": [t["name"] for t in h.get("themes", [])],
                        "about": f"{h.get('registrations_count', 0)} registered"})
    return out


def devfolio():
    d = json.loads(get("https://api.devfolio.co/api/search/hackathons",
                       {"type": "application_open", "from": 0, "size": 50}))
    out = []
    for hit in d.get("hits", {}).get("hits", []):
        h = hit["_source"]
        if not h.get("is_online") and h.get("country") != "India":
            continue
        s = h.get("hackathon_setting") or {}
        out.append({"key": f"devfolio:{h['slug']}", "source": "Devfolio", "name": h.get("name", ""),
                    "host": h.get("hosted_by") or "", "url": s.get("site") or f"https://{s.get('subdomain') or h['slug']}.devfolio.co",
                    "mode": "Online" if h.get("is_online") else ", ".join(x for x in (h.get("city"), h.get("state")) if x),
                    "starts": day(h.get("starts_at")), "deadline": day(s.get("reg_ends_at") or h.get("ends_at")),
                    "prize": "", "themes": [t.get("name", "") for t in h.get("themes") or [] if isinstance(t, dict)],
                    "about": text(h.get("tagline") or h.get("desc"))})
    return out


def unstop():
    out = []
    for p in range(1, 4):
        d = json.loads(get("https://unstop.com/api/public/opportunity/search-result?opportunity=hackathons"
                           f"&page={p}&per_page=30&oppstatus=open"))["data"]
        for h in d.get("data", []):
            if not h.get("regn_open"):
                continue
            reg = (h.get("regnRequirements") or {}).get("end_regn_dt")
            addr = h.get("address_with_country_logo") or {}
            mode = "Online" if h.get("region") == "online" else (addr.get("city") or "Offline")
            prize = ((h.get("prizes") or [{}])[0] or {}).get("rank", "")
            out.append({"key": f"unstop:{h['id']}", "source": "Unstop", "name": h["title"],
                        "host": (h.get("organisation") or {}).get("name", "").strip(), "url": h.get("seo_url"),
                        "mode": mode, "starts": "", "deadline": day(reg or h.get("end_date")),
                        "prize": text(prize, 60) + (" · entry fee" if h.get("isPaid") else ""),
                        "themes": [w.get("name", "") for w in h.get("workfunction") or []],
                        "about": f"{h.get('registerCount', 0)} registered"})
    return out


def hackerrank():
    """Contests that haven't ended (upcoming or live). Orchestrate rounds, hackathons, hiring contests."""
    d = json.loads(get("https://www.hackerrank.com/rest/contests/upcoming?offset=0&limit=50"))
    out = []
    for c in d.get("models", []):
        if c.get("ended") or c.get("archived"):
            continue
        start = time.strftime("%Y-%m-%d", time.gmtime(c["epoch_starttime"])) if c.get("epoch_starttime") else ""
        end = time.strftime("%Y-%m-%d", time.gmtime(c["epoch_endtime"])) if c.get("epoch_endtime") else ""
        out.append({"key": f"hackerrank:{c['slug']}", "source": "HackerRank", "name": c["name"].strip(),
                    "host": c.get("organization_name") or "HackerRank",
                    "url": f"https://www.hackerrank.com/contests/{c['slug']}", "mode": "Online",
                    "starts": start, "deadline": end, "live": bool(c.get("started")), "prize": "",
                    "themes": [(c.get("track") or {}).get("name", "")],
                    "about": text(c.get("description"), 200) or ("Live now" if c.get("started") else "Not started")})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--member", required=True)
    a = ap.parse_args()
    team = tomllib.loads((ROOT / "team.toml").read_text(encoding="utf-8"))
    mine = next((m for m in team.get("members", []) if m.get("id") == a.member), {})
    prio = [re.compile(p, re.I) for p in mine.get("priority_event_hosts", [])]
    seen = json.loads(SEEN.read_text(encoding="utf-8")).get(a.member, {}) if SEEN.exists() else {}
    soon = time.strftime("%Y-%m-%d", time.gmtime(time.time() + 86400))
    events, errors = [], []
    for name, fn in (("HackerRank", hackerrank), ("lablab.ai", lablab), ("Devpost", devpost),
                     ("Devfolio", devfolio), ("Unstop", unstop)):
        try:
            events += fn()
        except Exception as e:  # one site down shouldn't stop the others
            errors.append(f"{name}: {e}")
    today = time.strftime("%Y-%m-%d", time.gmtime())
    in2 = time.strftime("%Y-%m-%d", time.gmtime(time.time() + 2 * 86400))
    for e in events:
        e["priority"] = any(p.search(f"{e['source']} {e['host']} {e['name']}") for p in prio)
    keep = []
    for e in events:
        if e["deadline"] and e["deadline"] < soon:
            continue
        if e["key"] not in seen:
            keep.append(e)
        elif e["priority"] and today < e.get("starts", "") <= in2 and f"{e['key']}#soon" not in seen:
            keep.append({**e, "key": f"{e['key']}#soon", "reminder": True})  # starts within 2 days
    keep.sort(key=lambda e: (e["mode"] != "Online", e["deadline"] or "9999"))
    per = {}
    keep = [e for e in keep if e["priority"] or per.setdefault(e["source"], []).append(e) or len(per[e["source"]]) <= PER_SOURCE]
    keep.sort(key=lambda e: (not e["priority"], e["deadline"] or "9999"))
    print(json.dumps({"events": keep, "dropped_seen_or_past": len(events) - len(keep),
                      "errors": errors}, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
