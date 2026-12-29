#!/usr/bin/env python3
"""Build the email digest for one member (team.toml `email_digest = true`).

    python3 scripts/digest.py --member sudhanshu --applied applied.txt [--extras extras.json] --out digest.json
    python3 scripts/digest.py --member sudhanshu --sent digest.json    # after the email went out

Lists open roles that fit the member, pass their title rules, and were neither applied to
(--applied: Job IDs whose Sheet "Applied by" names them, one per line) nor emailed before
(data/state/emailed.json, {member id: {job id: date}}).

Also, when there is something to say:
- application news from the member's inbox (data/state/inbox.json, see scripts/inbox.py):
  OAs and interviews coming up (due within 48 hours shown first), and new updates not emailed yet;
- --extras, written by the watcher: {"prep": [...], "events": [...], "news": [...]}
  prep:   {"message", "thread", "company", "role", "stage", "due", "format", "topics": [], "practice": [{"name", "url"}],
           "tips": [], "sources": []}
  events: {"key", "name", "url", "host", "mode", "deadline", "prize", "why"}; plus "priority": true, "starts",
          "live", "reminder" as scripts/events.py sets them: priority ones get their own section at the top,
          are named in the subject and are never cut by MAX_EVENTS
  news:   {"key", "title", "url", "source", "why"}

Writes {"subject", "body" (plain text), "html" (the same email for Gmail's htmlBody), "send",
"ids", "inbox_messages", "prep_messages", "event_keys"}. Send the email only when "send" is true.
"""

import argparse
import html
import json
import re
import sys
import time
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from applier.filters import classify, entry_grade  # noqa: E402
from sheet_rows import TIER_LABEL, TYPE_LABEL, load, same_title, same_url  # noqa: E402
import inbox  # noqa: E402

EMAILED = ROOT / "data" / "state" / "emailed.json"
EVENTS_SEEN = ROOT / "data" / "state" / "events_seen.json"

# Pay pill colours per tier: (background, text).
PILL = {3: ("#e6f4ea", "#137333"), 2: ("#e8f0fe", "#1a56c4"), 1: ("#fef7e0", "#8a5a00"),
        0: ("#f1f3f4", "#5f6368"), -1: ("#f1f3f4", "#5f6368")}
# Stage pill colours, as for pay.
STAGE_PILL = {"oa": ("#fef7e0", "#8a5a00"), "oa_done": ("#e8f0fe", "#1a56c4"), "interview": ("#e6f4ea", "#137333"),
              "offer": ("#137333", "#ffffff"), "rejected": ("#fce8e6", "#a50e0e"), "closed": ("#f1f3f4", "#5f6368"),
              "applied": ("#f1f3f4", "#5f6368")}
STAGE_WORD = {"oa": "Online test", "oa_done": "Test done", "interview": "Interview", "offer": "Offer",
              "rejected": "Not selected", "closed": "Position closed", "applied": "Application received"}
MAX_ROLES = 60   # ~1.3 KB of HTML each; Gmail clips an email past ~100 KB, and the other sections need room
MAX_PREP, MAX_EVENTS, MAX_NEWS = 4, 8, 6
URGENT_HOURS = 48
FONT = "font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;"


def event_when(ev):
    """'Live now, ends 18 Dec' / 'Starts 20 Dec, ends 21 Dec' / 'Starts in 2 days' for a hackathon."""
    if ev.get("when"):
        return ev["when"]
    sd, dd = ev.get("starts"), ev.get("deadline")
    end = f"ends {inbox.short_day(dd)}" if dd else ""
    if ev.get("live"):
        return ", ".join(w for w in ("Live now", end) if w)
    if sd:
        return ", ".join(w for w in (f"Starts {inbox.short_day(sd)}", end) if w)
    return f"closes {inbox.short_day(dd)}" if dd else ""


SOURCE_NAMES = {"lablab": "lablab.ai", "devpost": "Devpost", "devfolio": "Devfolio", "unstop": "Unstop",
                "hackerrank": "HackerRank", "hackerearth": "HackerEarth", "luma": "Luma", "calendar": "Calendar"}


def ev_source(ev):
    """Where the hackathon is listed (Unstop, Devpost...): the event's source, else from its key or link."""
    if ev.get("source"):
        return ev["source"]
    k = (ev.get("key") or "").split(":")[0].lower()
    if k in SOURCE_NAMES:
        return SOURCE_NAMES[k]
    host = (urllib.parse.urlparse(ev.get("url") or "").hostname or "").lower()
    for dom, name in (("unstop", "Unstop"), ("devpost", "Devpost"), ("devfolio", "Devfolio"), ("lablab", "lablab.ai"), ("starfieldlabs", "lablab.ai"),
                      ("hackerrank", "HackerRank"), ("hackerearth", "HackerEarth"), ("lu.ma", "Luma"), ("luma.com", "Luma")):
        if dom in host:
            return name
    return host.removeprefix("www.")


def ev_prize(ev):
    """The prize line; says so when the listing doesn't publish one."""
    prize = (ev.get("prize") or "").strip()
    if prize:
        return prize
    return "check the page" if ev.get("calendar") else "not published on the listing"


def short_company(name):
    """'Meraki Labs (Nurix, Fermi)' -> 'Meraki Labs'."""
    return re.sub(r"\s*\(.*?\)", "", name).strip() or name


def clean_location(loc):
    """Drop a repeated '(India - Hyderabad)' tail and the 'India ' prefix Workday adds."""
    loc = re.sub(r"\s*\(.*?\)", "", loc or "").strip() or (loc or "")
    loc = re.sub(r"^India[ ,-]+(?=\w)", "", loc)
    return loc if len(loc) <= 40 else loc[:38].rstrip(" ,/") + "…"


def age(j):
    """'Posted 3 days ago' from the board's date, else when the scanner first saw it."""
    day, verb = (j.get("posted"), "Posted") if j.get("posted") else (j.get("first_seen"), "Found")
    try:
        d = (time.time() - time.mktime(time.strptime(day, "%Y-%m-%d"))) // 86400
    except (TypeError, ValueError):
        return ""
    if d < 1:
        return f"{verb} today"
    if d > 30:
        return f"{verb} over a month ago"
    return f"{verb} {int(d)} day{'' if d == 1 else 's'} ago"


def referrer_url(company):
    """LinkedIn people search at the company, 1st and 2nd connections only."""
    return ("https://www.linkedin.com/search/results/people/?keywords="
            + urllib.parse.quote(short_company(company)) + "&network=%5B%22F%22%2C%22S%22%5D")


def mail_url(thread):
    return f"https://mail.google.com/mail/u/0/#all/{thread}"


def left(hours):
    if hours is None:
        return "date not given"
    if hours < 1:
        return "under an hour left"
    return f"{hours} hours left" if hours < 48 else f"{hours // 24} days left"


def due_line(a):
    what = "Test" if a["stage"] == "oa" else "Interview"
    when = inbox.short_day(a.get("due")) if a.get("due") else "date not given"
    return f"{what}: {when} ({left(a.get('hours_left'))})" if a.get("due") else f"{what}: date not given in the email"


def inbox_news(member, extra):
    """What the inbox adds: upcoming OAs/interviews, new updates, prep notes."""
    st = inbox.status(member)
    upcoming = st["upcoming"]
    msgs = inbox.read_state().get(member, {}).get("messages", {})
    fresh = [dict(t, message=mid) for mid, t in msgs.items()
             if not t.get("emailed") and t["stage"] not in ("other", "ignore")]
    fresh.sort(key=lambda t: (t.get("date", ""), t["message"]), reverse=True)
    # One line per application, at its furthest stage: a test invite and "test done" show as "test done",
    # and a repeat confirmation doesn't hide either.
    latest = {}
    rank = lambda t: (t["stage"] in inbox.FINAL, inbox.RANK.get(t["stage"], 0), t.get("date", ""))
    for t in fresh:
        key = t.get("job_id") or (t["company"].lower(), (t.get("role") or "").lower(), t["message"] if not t.get("role") else "")
        if key not in latest or rank(t) > rank(latest[key]):
            latest[key] = t
    news = list(latest.values())
    soon = {u["message"] for u in upcoming}
    return {"upcoming": upcoming, "urgent": [u for u in upcoming if u["hours_left"] is not None
                                              and u["hours_left"] <= URGENT_HOURS],
            "big": [t for t in news if t["stage"] in ("oa", "interview", "offer")],
            "updates": [t for t in news if t["stage"] in ("oa", "oa_done", "interview", "offer") and t["message"] not in soon],
            "outcomes": [t for t in news if t["stage"] in ("rejected", "closed")],
            "received": [t for t in news if t["stage"] == "applied"],
            "fresh": [t["message"] for t in fresh],
            "prep": (extra.get("prep") or [])[:MAX_PREP]}


def tally(ts):
    """'Amazon ×10, Rubrik ×2, Trellix' from a list of updates."""
    counts = {}
    for t in ts:
        c = short_company(t["company"])
        counts[c] = counts.get(c, 0) + 1
    return ", ".join(f"{c} ×{n}" if n > 1 else c for c, n in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0])))


def text_body(m, n, stats, sections, names, tier, sheet, x):
    lines = [f"Hi {m['display']},", ""]
    if x["upcoming"]:
        lines += ["COMING UP", "-" * 40]
        for u in x["upcoming"]:
            flag = "DUE SOON: " if u in x["urgent"] else ""
            lines += [f"{flag}{u['company']}: {u['role']}", f"   {due_line(u)}", f"   Email: {mail_url(u['thread'])}", ""]
    if x["updates"] or x["outcomes"] or x["received"]:
        lines += ["APPLICATION UPDATES", "-" * 40]
        for t in x["updates"]:
            extra = f" ({t['detail']})" if t.get("detail") else ""
            lines += [f"{STAGE_WORD[t['stage']]}: {t['company']}, {t['role']}{extra}", f"   {mail_url(t['thread'])}"]
        for stage in ("rejected", "closed"):
            ts = [t for t in x["outcomes"] if t["stage"] == stage]
            if ts:
                lines.append(f"{STAGE_WORD[stage]}: {tally(ts)}")
        if x["received"]:
            lines.append(f"Applications confirmed: {tally(x['received'])}")
        lines.append("")
    if x["pevents"]:
        lines += ["PRIORITY HACKATHONS: sign up now, challenges may stay hidden until you have", "-" * 40]
        for ev in x["pevents"]:
            lines += [f"{'STARTS SOON: ' if ev.get('reminder') else ''}[{ev_source(ev)}] {ev['name']} ({ev.get('host') or ''})",
                      f"   {' · '.join(f for f in (ev.get('mode'), event_when(ev)) if f)}",
                      f"   Prize: {ev_prize(ev)}",
                      f"   {ev.get('why', '')}", f"   {ev['url']}", ""]
    for p in x["prep"]:
        lines += [f"HOW TO PREPARE: {p['company']}, {p['role']} ({STAGE_WORD.get(p.get('stage'), '')})", "-" * 40]
        if p.get("format"):
            lines += [f"Format: {p['format']}"]
        lines += [f"- {t}" for t in p.get("topics", [])]
        if p.get("practice"):
            lines += ["Practise:"] + [f"  {q['name']}: {q.get('url', '')}" for q in p["practice"]]
        lines += [f"Tip: {t}" for t in p.get("tips", [])]
        if p.get("sources"):
            lines += ["Sources: " + ", ".join(p["sources"])]
        lines.append("")
    if n:
        lines += [f"{n} role{'' if n == 1 else 's'} you can apply to (entry level, India, not applied yet).", stats, ""]
    i = 0
    for title, sub, js in sections:
        lines += [title.upper(), sub, "-" * 40, ""]
        for j in js:
            i += 1
            pay = TIER_LABEL.get(tier(j), "Not published")
            facts = " · ".join(x_ for x_ in ("Pay not published" if pay == "Not published" else pay,
                                             TYPE_LABEL.get(j.get("type"), ""), clean_location(j.get("location")),
                                             age(j)) if x_)
            lines += [f"{i}. {j['company']}: {j['title']}", f"   {facts}", f"   Apply: {j['url']}", ""]
    if n:
        lines += ["ASK FOR A REFERRAL FIRST",
                  "If you know someone at " + ", ".join(names) + ", message them before you apply.", ""]
    if x["oevents"]:
        lines += ["HACKATHONS AND EVENTS", "-" * 40]
        for ev in x["oevents"]:
            facts = " · ".join(f for f in (ev.get("mode"), f"closes {inbox.short_day(ev['deadline'])}" if ev.get("deadline") else "") if f)
            lines += [f"[{ev_source(ev)}] {ev['name']} ({ev.get('host') or ''})", f"   {facts}", f"   Prize: {ev_prize(ev)}",
                      f"   {ev.get('why', '')}", f"   {ev['url']}", ""]
    if x["news"]:
        lines += ["WORTH KNOWING", "-" * 40]
        for nw in x["news"]:
            lines += [f"{nw['title']} ({nw.get('source', '')})", f"   {nw.get('why', '')}", f"   {nw['url']}", ""]
    lines += [f"All roles are in the Sheet: {sheet}",
              "Put your name in Applied by there and the role won't be emailed again."]
    return "\n".join(lines)


def html_body(m, n, stats, sections, names, tier, sheet, x, headline, preview):
    # Inline styles only (Gmail drops most <style> rules); kept short so 50+ roles stay under
    # Gmail's ~100 KB clipping limit.
    e = html.escape

    def heading(title, sub="", count=None):
        c = f' <span style="color:#5f6368;font-weight:400">({count})</span>' if count is not None else ""
        s = f'<div style="font-size:13px;color:#5f6368;margin-top:2px">{e(sub)}</div>' if sub else ""
        return f"""<tr><td style="padding:20px 0 10px">
<div style="font-size:18px;font-weight:700;color:#202124">{e(title)}{c}</div>{s}</td></tr>"""

    def box(inner, bg="#fff", border="#e3e6ea", accent=None):
        left_ = f"border-left:4px solid {accent};" if accent else ""
        return f"""<tr><td style="padding:0 0 10px"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="border:1px solid {border};{left_}border-radius:8px;background:{bg}"><tr><td style="padding:12px 14px">
{inner}
</td></tr></table></td></tr>"""

    def pill(text, colours):
        bg, fg = colours
        return f'<span style="padding:1px 7px;border-radius:9px;background:{bg};color:{fg};font-weight:600">{e(text)}</span>'

    def link(url, text):
        return f'<a href="{e(url)}" style="font-size:13px;color:#1a73e8;text-decoration:none">{e(text)}</a>'

    def card(j):
        bg, fg = PILL.get(tier(j), PILL[0])
        pay = TIER_LABEL.get(tier(j), "Not published")
        pay = "Pay not published" if pay == "Not published" else pay
        meta = " &middot; ".join(e(x_) for x_ in (TYPE_LABEL.get(j.get("type"), ""),
                                                 clean_location(j.get("location")), age(j)) if x_)
        url = e(j["url"])
        return box(f"""<div style="font-size:12px;color:#5f6368;font-weight:600;text-transform:uppercase">{e(j['company'])}</div>
<div style="font-size:16px;font-weight:600;margin:2px 0 6px"><a href="{url}" style="color:#202124;text-decoration:none">{e(j['title'])}</a></div>
<div style="font-size:13px;color:#5f6368;line-height:1.8;margin-bottom:10px">{pill(pay, (bg, fg))}&nbsp; {meta}</div>
<a href="{url}" style="padding:6px 14px;background:#1a73e8;color:#fff;border-radius:6px;font-size:13px;font-weight:600;text-decoration:none">Apply</a>&nbsp;&nbsp; {link(referrer_url(j['company']), 'People you know there →')}""", accent=fg)

    body = []
    if x["upcoming"]:
        rows = []
        for u in x["upcoming"]:
            hot = u in x["urgent"]
            colour = "#a50e0e" if hot else "#202124"
            rows.append(f"""<div style="padding:8px 0;border-top:1px solid #f3d2cf">
<div style="font-size:15px;font-weight:600;color:{colour}">{'Due soon: ' if hot else ''}{e(short_company(u['company']))}, {e(u['role'])}</div>
<div style="font-size:13px;color:#3c4043;margin:2px 0 4px">{e(due_line(u))}</div>{link(mail_url(u['thread']), 'Open the email →')}</div>""")
        body.append(f"""<tr><td style="padding:16px 0 0"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#fce8e6;border-radius:8px"><tr><td style="padding:14px 16px">
<div style="font-size:16px;font-weight:700;color:#a50e0e">Coming up</div>
<div style="font-size:13px;color:#5f6368;margin-bottom:4px">Online tests and interviews from your inbox, soonest first.</div>
{''.join(rows)}</td></tr></table></td></tr>""")
    if x["pevents"]:
        cards = []
        for ev in x["pevents"]:
            facts = " &middot; ".join(e(f) for f in (ev.get("mode"), event_when(ev)) if f)
            cards.append(f"""<div style="padding:10px 0;border-top:1px solid #e1bee7">
<div style="font-size:12px;color:#7b1fa2;font-weight:600;text-transform:uppercase">{'Starts soon &middot; ' if ev.get('reminder') else ''}{e(ev_source(ev))} &middot; {e(ev.get('host') or '')}</div>
<div style="font-size:16px;font-weight:600;margin:2px 0 4px"><a href="{e(ev['url'])}" style="color:#202124;text-decoration:none">{e(ev['name'])}</a></div>
<div style="font-size:13px;color:#5f6368;margin-bottom:4px">{facts}</div>
<div style="font-size:13px;color:#202124;margin-bottom:6px"><b>Prize:</b> {e(ev_prize(ev))}</div>
<div style="font-size:13px;color:#3c4043;line-height:1.5;margin-bottom:8px">{e(ev.get('why', ''))}</div>
<a href="{e(ev['url'])}" style="padding:6px 14px;background:#7b1fa2;color:#fff;border-radius:6px;font-size:13px;font-weight:600;text-decoration:none">Open and sign up</a></div>""")
        body.append(f"""<tr><td style="padding:16px 0 0"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#f3e5f5;border-radius:8px"><tr><td style="padding:14px 16px">
<div style="font-size:16px;font-weight:700;color:#7b1fa2">Priority hackathons</div>
<div style="font-size:13px;color:#5f6368;margin-bottom:4px">Sign up as soon as you see these; the challenges can stay hidden until you have.</div>
{''.join(cards)}</td></tr></table></td></tr>""")
    if x["updates"] or x["outcomes"] or x["received"]:
        body.append(heading("Application updates", "From your inbox since the last email"))
        for t in x["updates"]:
            detail = f'<div style="font-size:13px;color:#5f6368;margin-top:4px">{e(t["detail"])}</div>' if t.get("detail") else ""
            body.append(box(f"""<div style="font-size:12px;color:#5f6368;font-weight:600;text-transform:uppercase">{e(t['company'])}</div>
<div style="font-size:15px;font-weight:600;margin:2px 0 6px;color:#202124">{e(t['role'] or 'Application')}</div>
<div style="font-size:13px;line-height:1.8">{pill(STAGE_WORD[t['stage']], STAGE_PILL[t['stage']])}&nbsp; <span style="color:#5f6368">{e(inbox.short_day(t.get('date')))}</span></div>{detail}
<div style="margin-top:6px">{link(mail_url(t['thread']), 'Open the email →')}</div>""", accent=STAGE_PILL[t["stage"]][1]))
        rows = [(STAGE_WORD[st], [t for t in x["outcomes"] if t["stage"] == st]) for st in ("rejected", "closed")]
        rows.append(("Applications confirmed", x["received"]))
        rows = "".join(f'<div style="font-size:13px;color:#3c4043;line-height:1.6;margin:2px 0"><b>{e(w)} ({len(ts)}):</b> {e(tally(ts))}</div>'
                       for w, ts in rows if ts)
        if rows:
            body.append(box(rows))
    for p in x["prep"]:
        topics = "".join(f"<li>{e(t)}</li>" for t in p.get("topics", []))
        practice = "".join(f'<li><a href="{e(q.get("url", ""))}" style="color:#1a73e8;text-decoration:none">{e(q["name"])}</a></li>'
                           for q in p.get("practice", []))
        tips = "".join(f"<li>{e(t)}</li>" for t in p.get("tips", []))
        srcs = " &middot; ".join(f'<a href="{e(s)}" style="color:#80868b">{e(urllib.parse.urlparse(s).hostname or s)}</a>'
                                 for s in p.get("sources", []))
        ul = 'style="margin:4px 0 8px;padding-left:20px;font-size:13px;color:#3c4043;line-height:1.6"'
        when = f" &middot; {e(inbox.short_day(p['due']))}" if p.get("due") else ""
        body.append(heading(f"How to prepare: {short_company(p['company'])}", f"{p['role']} · {STAGE_WORD.get(p.get('stage'), '')}"))
        body.append(box(f"""<div style="font-size:13px;color:#3c4043;line-height:1.5">{e(p.get('format', ''))}{when}</div>
{f'<div style="font-size:13px;font-weight:700;margin-top:10px">What to study</div><ul {ul}>{topics}</ul>' if topics else ''}
{f'<div style="font-size:13px;font-weight:700">Practise</div><ul {ul}>{practice}</ul>' if practice else ''}
{f'<div style="font-size:13px;font-weight:700">Tips</div><ul {ul}>{tips}</ul>' if tips else ''}
{f'<div style="font-size:11px;color:#80868b">Sources: {srcs}</div>' if srcs else ''}""", accent="#8a5a00"))
    for title, sub, js in sections:
        body.append(heading(title, sub, len(js)))
        body += [card(j) for j in js]
    if n:
        body.append(f"""<tr><td style="padding:8px 0 0">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#fef7e0;border-radius:8px"><tr><td style="padding:16px">
<div style="font-size:15px;font-weight:700;color:#202124;margin-bottom:6px">Ask for a referral first</div>
<div style="font-size:14px;color:#3c4043;line-height:1.5">If you know someone at {e(', '.join(names))}, message them before you apply. Each role's &ldquo;People you know there&rdquo; link opens LinkedIn with your 1st and 2nd connections at that company.</div>
</td></tr></table></td></tr>""")
    if x["oevents"]:
        body.append(heading("Hackathons and events", "Open for registration, online or in India", len(x["oevents"])))
        for ev in x["oevents"]:
            facts = " &middot; ".join(e(f) for f in (ev.get("mode"), f"closes {inbox.short_day(ev['deadline'])}" if ev.get("deadline") else "") if f)
            body.append(box(f"""<div style="font-size:12px;color:#5f6368;font-weight:600;text-transform:uppercase">{e(ev_source(ev))} &middot; {e(ev.get('host') or '')}</div>
<div style="font-size:15px;font-weight:600;margin:2px 0 4px"><a href="{e(ev['url'])}" style="color:#202124;text-decoration:none">{e(ev['name'])}</a></div>
<div style="font-size:13px;color:#5f6368;margin-bottom:4px">{facts}</div>
<div style="font-size:13px;color:#202124;margin-bottom:6px"><b>Prize:</b> {e(ev_prize(ev))}</div>
<div style="font-size:13px;color:#3c4043;line-height:1.5;margin-bottom:6px">{e(ev.get('why', ''))}</div>{link(ev['url'], 'Details →')}""", accent="#7b1fa2"))
    if x["news"]:
        body.append(heading("Worth knowing", "Hiring news and programmes for your batch"))
        items = "".join(f"""<div style="padding:8px 0;border-top:1px solid #eceff1"><a href="{e(nw['url'])}" style="font-size:14px;font-weight:600;color:#202124;text-decoration:none">{e(nw['title'])}</a>
<div style="font-size:13px;color:#5f6368;margin-top:2px">{e(nw.get('source', ''))}{' &middot; ' if nw.get('source') else ''}{e(nw.get('why', ''))}</div></div>""" for nw in x["news"])
        body.append(box(items))

    sub = "Entry level, in India, and not applied to yet." if n else "Your applications, what to prepare for, and what's on."
    return f"""<!doctype html><html><head><meta charset="utf-8"></head><body style="margin:0;padding:0;background:#f4f6f8">
<div style="display:none;max-height:0;overflow:hidden">{e(preview)}</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#f4f6f8"><tr><td align="center" style="padding:24px 12px">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:600px;{FONT}">
<tr><td style="padding:24px;background:#202124;border-radius:10px">
<div style="font-size:12px;color:#9aa0a6;letter-spacing:.6px;text-transform:uppercase">Applier &middot; {e(time.strftime('%d %b %Y'))}</div>
<div style="font-size:24px;font-weight:700;color:#fff;margin:8px 0 6px">Hi {e(m['display'])}, {e(headline)}</div>
<div style="font-size:14px;color:#dadce0">{e(sub)}</div>
<div style="font-size:14px;color:#8ab4f8;font-weight:600;margin-top:12px">{e(stats)}</div>
</td></tr>
{''.join(body)}
<tr><td align="center" style="padding:24px 0 8px">
<a href="{e(sheet)}" style="display:inline-block;padding:10px 20px;border:1px solid #1a73e8;color:#1a73e8;border-radius:6px;font-size:14px;font-weight:600;text-decoration:none">Open the Sheet</a>
<div style="font-size:12px;color:#80868b;margin-top:14px;line-height:1.5">Each role is emailed once. Put your name in the Sheet's Applied by column to keep it off later emails.<br>Application updates come only from job-board, test-platform and company senders; nothing else in your inbox is read.<br>Sent by the Applier watcher after a scan.</div>
</td></tr></table></td></tr></table></body></html>"""


def record_sent(member, sent):
    emailed = json.loads(EMAILED.read_text(encoding="utf-8")) if EMAILED.exists() else {}
    mine = emailed.setdefault(member, {})
    today = time.strftime("%Y-%m-%d")
    for jid in sent["ids"]:
        mine.setdefault(jid, today)
    EMAILED.write_text(json.dumps(emailed, indent=1, ensure_ascii=False), encoding="utf-8")
    st = inbox.read_state()
    msgs = st.get(member, {}).get("messages", {})
    for mid in sent.get("inbox_messages", []):
        if mid in msgs:
            msgs[mid]["emailed"] = True
    for mid in sent.get("prep_messages", []):
        if mid in msgs:
            msgs[mid]["prepped"] = True
    if st:
        inbox.write_state(st)
    if sent.get("event_keys"):
        seen = json.loads(EVENTS_SEEN.read_text(encoding="utf-8")) if EVENTS_SEEN.exists() else {}
        for k in sent["event_keys"]:
            seen.setdefault(member, {}).setdefault(k, today)
        EVENTS_SEEN.write_text(json.dumps(seen, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"recorded {len(mine)} emailed roles, {len(sent.get('inbox_messages', []))} inbox updates, "
          f"{len(sent.get('prep_messages', []))} prep notes, {len(sent.get('event_keys', []))} events/news for {member}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--member", required=True)
    ap.add_argument("--applied", help="file of Job IDs this member already applied to")
    ap.add_argument("--extras", help="prep notes, events and news written by the watcher (JSON)")
    ap.add_argument("--out", help="where to write the digest JSON")
    ap.add_argument("--sent", help="a digest JSON that was emailed: record what it carried")
    a = ap.parse_args()

    if a.sent:
        return record_sent(a.member, json.loads(Path(a.sent).read_text(encoding="utf-8")))
    if not a.out:
        sys.exit("pass --out FILE or --sent FILE")

    emailed = json.loads(EMAILED.read_text(encoding="utf-8")) if EMAILED.exists() else {}
    team, companies, state = load()
    m = next((x for x in team["members"] if x["id"] == a.member), None)
    if not m:
        sys.exit(f"no member {a.member!r} in team.toml")
    applied = set()
    if a.applied:
        applied = {l.strip() for l in Path(a.applied).read_text().splitlines() if l.strip()}
    done = applied | set(emailed.get(a.member, {}))

    roles, seen = [], set()
    for jid, j in sorted(state.items(), key=lambda kv: (kv[1].get("company", ""), kv[1].get("title", ""))):
        if j.get("status") != "open" or a.member not in j.get("fits", {}) or jid in done:
            continue
        if classify(j["title"], m, early=j.get("early", False))[0] is None:
            continue
        # The same role can be both hand-added and scanned; list it once.
        keys = {same_url(j.get("url")), (j.get("company_id"), same_title(j.get("title")))} - {""}
        if keys & seen:
            continue
        seen |= keys
        roles.append(j)

    prefer = m.get("prefer", [])
    tier = lambda j: (companies.get(j.get("company_id")) or {}).get("tier", 0)
    grade = lambda j: entry_grade((j.get("fits") or {}).get(a.member), j.get("title"),
                                  j.get("type"), m.get("graduation_year"))
    focus = lambda j: 0 if any(re.search(p, j["title"], re.I) for p in prefer) else 1
    interns_first = lambda j: 0 if j.get("type") == "intern" else 1
    # How entry level the role really is comes first, then interns, then the member's focus,
    # and only then pay. Sorting by pay alone buried the 2027 intern and new-grad postings
    # under big-name "SDE I" roles that screen for a year of professional experience.
    # Companies the member asked to hear about first (team.toml `priority_companies`, regexes on
    # the company name): listed in their own section at the top, named in the subject, and never
    # cut by MAX_ROLES.
    priority = m.get("priority_companies", [])
    pri = lambda j: any(re.search(p, j["company"], re.I) for p in priority)
    roles.sort(key=lambda j: (0 if pri(j) else 1, grade(j), interns_first(j), focus(j), -tier(j), j["company"], j["title"]))
    first = [j for j in roles if pri(j)]
    roles = first + [j for j in roles if not pri(j)][:max(MAX_ROLES - len(first), 0)]
    # the rest are not marked emailed, so the next digest has them
    at_grade = lambda n: [j for j in roles if grade(j) == n and not pri(j)]
    level = {0: "entry level", 1: "asks for about a year", 2: "level not stated"}
    sections = [(t, sub, js) for t, sub, js in (
        ("Priority companies", "Roles that fit you at the companies you asked to hear about first ("
         + ", ".join(dict.fromkeys(short_company(j["company"]) + ": " + level.get(grade(j), "") for j in first)) + ")",
         first),
        ("Entry level and interns", "Interns first, then new-grad and 0-2 year postings", at_grade(0)),
        ("Asks for about a year", "Worth a shot, but these screen for a year of paid work", at_grade(1)),
        ("Level not stated", "The description never said; check the posting before spending time", at_grade(2))) if js]

    extra = json.loads(Path(a.extras).read_text(encoding="utf-8")) if a.extras else {}
    x = inbox_news(a.member, extra)
    evs = extra.get("events") or []
    x["pevents"] = [ev for ev in evs if ev.get("priority")]
    x["oevents"] = [ev for ev in evs if not ev.get("priority")][:max(MAX_EVENTS - len(x["pevents"]), 3)]
    x["events"] = x["pevents"] + x["oevents"]
    x["news"] = (extra.get("news") or [])[:MAX_NEWS]

    top = [j for j in roles if focus(j) == 0]
    n = len(roles)
    names = list(dict.fromkeys(short_company(j["company"]) for j in roles))
    by_pay = [short_company(j["company"]) for j in sorted(roles, key=lambda j: -tier(j))]
    lead = list(dict.fromkeys(by_pay))[:3]
    more = len(names) - len(lead)
    big = x["big"]
    stats = [f"{len(first)} at priority companies" if first else "",
             f"{len(x['pevents'])} priority hackathon{'' if len(x['pevents']) == 1 else 's'}" if x["pevents"] else "",
             f"{len(x['urgent'])} due within 48 hours" if x["urgent"] else "",
             f"{len(x['outcomes'])} decision{'' if len(x['outcomes']) == 1 else 's'}" if x["outcomes"] else "",
             f"{len(top)} best fit" if top else "",
             f"{sum(tier(j) >= 2 for j in roles)} pay ₹20 LPA+" if n else "",
             f"{sum(j.get('type') == 'intern' for j in roles)} internships" if n else "",
             f"{len(x['oevents'])} hackathons" if x["oevents"] else ""]
    stats = " · ".join(s for s in stats if s)

    subject = []
    for ev in x["pevents"][:2]:
        subject.append(f"PRIORITY HACKATHON: {ev['name']} ({event_when(ev)})")
    if first:
        j0 = first[0]
        subject.append(f"PRIORITY: {short_company(j0['company'])} {j0['title']}"
                       + (f" (+{len(first) - 1} more)" if len(first) > 1 else ""))
    for u in x["urgent"][:2]:
        what = "test" if u["stage"] == "oa" else "interview"
        subject.append(f"{short_company(u['company'])} {what} {inbox.short_day(u.get('due'))}")
    for t in big[:2]:
        s = f"{STAGE_WORD[t['stage']]}: {short_company(t['company'])}"
        if not any(short_company(t["company"]) in p for p in subject):
            subject.append(s)
    if n:
        subject.append(f"{n} SDE role{'' if n == 1 else 's'} to apply to: {', '.join(lead)}" + (f" and {more} more" if more > 0 else ""))
    if not subject and x["fresh"]:
        subject.append(f"{len(x['fresh'])} application updates")
    if not subject and (x["events"] or x["news"]):
        subject.append("Hackathons and news for you")
    if x["urgent"] and not first and not x["pevents"]:
        subject[0] = "Due soon: " + subject[0]
    subject = " · ".join(subject)

    headline = (f"{short_company(first[0]['company'])} has a role for you" if first
                else "a priority hackathon needs you" if x["pevents"]
                else f"{n} role{'' if n == 1 else 's'} to apply to" if n and not (x["urgent"] or big)
                else "something needs you soon" if x["urgent"]
                else "news on your applications" if big else "here's your update")
    preview = stats + (". Top: " + ", ".join(names[:4]) if names else "")
    send = bool(n or x["urgent"] or x["fresh"] or x["prep"] or x["events"] or x["news"])
    out = {"subject": subject,
           "body": text_body(m, n, stats, sections, names, tier, team["sheet"]["url"], x),
           "html": html_body(m, n, stats, sections, names, tier, team["sheet"]["url"], x, headline, preview),
           "send": send,
           "ids": [j["id"] for j in roles],
           "inbox_messages": x["fresh"],
           "prep_messages": [p["message"] for p in x["prep"] if p.get("message")],
           "event_keys": [ev["key"] for ev in x["events"] + x["news"] if ev.get("key")]}
    Path(a.out).write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"{n} roles, {len(x['updates'])} updates, {len(x['outcomes'])} decisions, {len(x['received'])} confirmations, {len(x['upcoming'])} upcoming "
          f"({len(x['urgent'])} urgent), {len(x['prep'])} prep, {len(x['events'])} events, {len(x['news'])} news "
          f"for {a.member} -> {a.out} (send: {send}, {len(out['html']) // 1024} KB)")


if __name__ == "__main__":
    main()
