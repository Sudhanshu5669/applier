#!/usr/bin/env python3
"""List open hackathons a member could join, for the email digest.

    python3 scripts/events.py --member sudhanshu > events.json

Reads HackerRank, HackerEarth, Luma, lablab.ai, Devpost, Devfolio, Unstop and the BharatCode Build League
page (a priority entry whenever its headline changes, i.e. a new round) (stdlib only), plus
data/event_calendar.json: annual hiring hackathons that get one priority reminder a year. Keeps events that are online or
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
CALENDAR = ROOT / "data" / "event_calendar.json"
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
    s = html.unescape(re.sub(r"<[^>]+>", " ", (s or "").replace("\\n", " ")))  # some listings double-escape newlines
    s = re.sub(r"\s+", " ", s).strip()
    return s if len(s) <= n else s[:n - 1].rsplit(" ", 1)[0] + "…"


def day(iso):
    return (iso or "")[:10]


CURRENCY = {"INR": "₹", "USD": "$", "EUR": "€", "GBP": "£"}


def money(n, code="INR"):
    """12500 -> '₹12,500'; Indian digit grouping (₹1,50,000) for rupees."""
    n = int(round(float(n)))
    s = str(abs(n))
    if code == "INR" and len(s) > 3:
        head, tail = s[:-3], s[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:])
            head = head[:-2]
        s = ",".join(([head] if head else []) + parts + [tail])
    else:
        s = f"{n:,}"
    return f"{CURRENCY.get(code, code + ' ')}{s}"


def unstop_prize(prizes):
    """Top prizes with their cash, e.g. 'First Place ₹11,000 · Second Place ₹7,000 · +3 more'.
    Falls back to the 'others' text (vouchers, goodies, internship offers) when no cash is listed."""
    parts = []
    for p in prizes or []:
        rank = (p.get("rank") or "").strip()
        if p.get("cash"):
            parts.append(f"{rank} {money(p['cash'], p.get('currencyCode') or 'INR')}".strip()
                         + (f" {p['cash_postfix']}" if p.get("cash_postfix") else ""))
        elif text(p.get("others"), 70):
            parts.append(f"{rank}: {text(p['others'], 70)}".strip(": "))
        elif p.get("pre_placement_internship") or p.get("pre_placement_opportunity"):
            parts.append(f"{rank}: internship/PPO".strip(": "))
    extra = f" · +{len(parts) - 3} more" if len(parts) > 3 else ""
    return " · ".join(parts[:3]) + extra


def details_prize(details):
    """When a listing's structured prize list is empty, the rules often say it in the description:
    'Prize: An internship opportunity ...', 'Prizes: ...', 'Rewards: ...'. Take that sentence only."""
    t = text(details, 20000)
    m = re.search(r"\b(?:Prizes?|Rewards?|Prize pool)\s*[:\-–]\s*(.+?)(?:(?<=[.!])\s+(?=[A-Z])|$)", t)
    if not m:
        return ""
    return text(m.group(1), 140)


def devfolio_prize(prizes):
    """Devfolio lists prize names, sometimes with the amount in the name or description."""
    seen, parts = set(), []
    for p in prizes or []:
        name, desc = text(p.get("name"), 60), text(p.get("desc"), 80)
        if not name or name in seen:
            continue
        seen.add(name)
        has_money = re.search(r"[₹$€£]|\b(?:inr|usd|rs\.?|lakh|credits?)\b", f"{name} {desc}", re.I)
        parts.append(name if not desc or not has_money or re.search(r"[₹$€£]", name) else f"{name}: {desc}")
    if not parts:
        return ""
    amounts = any(re.search(r"[₹$€£]", x) for x in parts)
    extra = f" · +{len(parts) - 3} more" if len(parts) > 3 else ""
    out = " · ".join(parts[:3])
    if len(out) > 170:
        out = out[:169].rsplit(" ", 1)[0] + "…"
    return out + extra + ("" if amounts else " (amount not stated)")


def period_end(s):
    """Devpost's 'Aug 26 - Oct 30, 2026' or 'Oct 01 - 30, 2026' -> '2026-10-30'."""
    m = re.search(r"(?:([A-Za-z]{3})\w* )?(\d{1,2}), (\d{4})\s*$", s or "")
    if not m:
        return ""
    mon = m.group(1) or (re.findall(r"[A-Za-z]{3}", s) or [""])[-1]
    return f"{m.group(3)}-{MONTHS.get(mon.lower(), 0):02d}-{int(m.group(2)):02d}" if mon.lower() in MONTHS else ""


def lablab():
    """lablab.ai is now Starfield Labs: the list page marks past cards "Ended"; dates are in each event page's JSON-LD."""
    base = "https://starfieldlabs.ai/ai-hackathons"
    parts = re.split(r'<a [^>]*?href="/ai-hackathons/([a-z0-9-]+)"', get(base))
    if len(parts) < 3:
        raise ValueError("no event cards on the list page (layout changed?)")
    out = {}
    for slug, seg in zip(parts[1::2], parts[2::2]):
        words = [html.unescape(t).strip() for t in re.split(r"<[^>]+>", seg[seg.find(">") + 1:])]
        words = [w for w in words if w]
        if not words or "Ended" in words:
            continue
        url = f"{base}/{slug}"
        ev = {}
        for block in re.findall(r'<script[^>]*ld\+json[^>]*>(.*?)</script>', get(url), re.S):
            d = json.loads(block)
            if d.get("@type") == "Event":
                ev = d
        i = words.index("Top prize") + 1 if "Top prize" in words else 0
        out[slug] = {"key": f"lablab:{slug}", "source": "lablab.ai", "name": words[0], "host": "lablab.ai",
                     "url": url, "mode": "Online", "starts": day(ev.get("startDate")),
                     "deadline": day(ev.get("endDate")), "prize": words[i] if 0 < i < len(words) else "",
                     "themes": ["AI"], "about": text(ev.get("description") or (words[1] if len(words) > 1 else ""))}
        time.sleep(1)
    return list(out.values())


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
                        "prize": (text(h.get("prize_amount", ""), 40).replace("$ ", "$") + " in prizes")
                                 if h.get("prize_amount") else "",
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
                    "prize": devfolio_prize(h.get("prizes")),
                    "themes": [t.get("name", "") for t in h.get("themes") or [] if isinstance(t, dict)],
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
            prize = unstop_prize(h.get("prizes")) or details_prize(h.get("details"))
            out.append({"key": f"unstop:{h['id']}", "source": "Unstop", "name": h["title"],
                        "host": (h.get("organisation") or {}).get("name", "").strip(), "url": h.get("seo_url"),
                        "mode": mode, "starts": "", "deadline": day(reg or h.get("end_date")),
                        "prize": text(prize, 140) + (" · entry fee" if h.get("isPaid") else ""),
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


def hackerearth():
    """HackerEarth's public feed (the one its browser extension reads): ongoing and upcoming challenges."""
    out = []
    for c in json.loads(get("https://www.hackerearth.com/chrome-extension/events/")).get("response", []):
        if c.get("college"):
            continue
        out.append({"key": "hackerearth:" + c["url"].rstrip("/").rsplit("/", 1)[-1], "source": "HackerEarth",
                    "name": c["title"].strip(), "host": "HackerEarth", "url": c["url"], "mode": "Online",
                    "starts": day(c.get("start_utc_tz", "").replace(" ", "T")), "deadline": day(c.get("end_utc_tz", "").replace(" ", "T")),
                    "live": c.get("status") == "ONGOING", "prize": "", "themes": [c.get("challenge_type", "")],
                    "about": text(c.get("description"), 200)})
    return out


LUMA_NAME = re.compile(r"hack|build-?a-?thon|orchestrate|build (day|sprint)", re.I)


def luma():
    """Luma's public discover search. Events there are RSVP pages, often local meetups: keep those whose
    name says hackathon/buildathon and that are in India (country or Asia/Kolkata time zone), plus any
    Orchestrate."""
    out = {}
    for q in ("hackathon", "buildathon", "orchestrate"):
        d = json.loads(get(f"https://api.lu.ma/discover/get-paginated-events?pagination_limit=50&query={q}"))
        for en in d.get("entries", []):
            e = en["event"]
            g = e.get("geo_address_info") or {}
            in_india = g.get("country") == "India" or e.get("timezone") == "Asia/Kolkata"
            if not LUMA_NAME.search(e["name"]) or not (in_india or re.search(r"hackerrank.*orchestrate", e["name"], re.I)):
                continue
            hosts = [h.get("name") for h in en.get("hosts", []) if h.get("name")]
            out[e["api_id"]] = {"key": f"luma:{e['url']}", "source": "Luma", "name": e["name"].strip(),
                                "host": hosts[0] if hosts else (en.get("calendar") or {}).get("name", ""),
                                "url": f"https://luma.com/{e['url']}",
                                "mode": g.get("city") or ("India" if in_india else "Online"),
                                "starts": day(e.get("start_at")), "deadline": day(e.get("end_at")), "prize": "",
                                "themes": [], "about": text((en.get("calendar") or {}).get("description_short"), 200)}
    return list(out.values())


def bharatcode():
    """BharatCode Build League: runs in rounds with no feed or dates, so watch the page's headline.
    A new headline (e.g. "Round 1 results" -> a Round 2 announcement) is a new key, so it is listed again."""
    page = get("https://bharatcode.ai/hackathon")
    m = re.search(r"<h1[^>]*>(.*?)</h1>", page, re.S)
    if not m:
        raise ValueError("no headline on bharatcode.ai/hackathon (page layout changed?)")
    head = text(m.group(1), 120)
    slug = re.sub(r"[^a-z0-9]+", "-", head.lower()).strip("-")
    return [{"key": f"bharatcode:{slug}", "source": "BharatCode", "name": f"BharatCode: {head}",
             "host": "BharatCode", "url": "https://bharatcode.ai/hackathon", "mode": "Check the page",
             "starts": "", "deadline": "", "prize": "₹10,000 first prize (reported on the page)", "themes": [],
             "about": "Build a working project, publish it on GitHub; judged on GitHub stars, site votes and judges. "
                      "The page's headline changed, so check whether a new round is open.",
             "priority": True}]


def calendar_reminders(events, today):
    """One priority reminder per year for each recurring hiring hackathon whose window is open now,
    unless a scanned listing already covers it."""
    if not CALENDAR.exists():
        return []
    md, out = today[5:], []
    for c in json.loads(CALENDAR.read_text(encoding="utf-8")).get("entries", []):
        if not (c["remind_from"] <= md <= c["until"]):
            continue
        if any(re.search(c["match"], f"{e['name']} {e['host']}", re.I) for e in events):
            continue
        out.append({"key": f"calendar:{c['id']}:{today[:4]}", "source": "Calendar", "name": c["name"],
                    "host": c["host"], "url": c["url"], "mode": "Check the page", "starts": "", "deadline": "",
                    "when": c["when"], "why": c["note"], "prize": "", "themes": [], "about": c["note"],
                    "priority": True, "calendar": True})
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
    for name, fn in (("HackerRank", hackerrank), ("HackerEarth", hackerearth), ("Luma", luma),
                     ("lablab.ai", lablab), ("Devpost", devpost), ("Devfolio", devfolio), ("Unstop", unstop),
                     ("BharatCode", bharatcode)):
        try:
            events += fn()
        except Exception as e:  # one site down shouldn't stop the others
            errors.append(f"{name}: {e}")
    today = time.strftime("%Y-%m-%d", time.gmtime())
    in2 = time.strftime("%Y-%m-%d", time.gmtime(time.time() + 2 * 86400))
    events += calendar_reminders(events, today)
    for e in events:
        e.setdefault("priority", False)
        e["priority"] = e["priority"] or any(p.search(f"{e['source']} {e['host']} {e['name']}") for p in prio)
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
