#!/usr/bin/env python3
"""Build the email digest of open roles for one member (team.toml `email_digest = true`).

    python3 scripts/digest.py --member sudhanshu --applied applied.txt --out digest.json
    python3 scripts/digest.py --member sudhanshu --sent digest.json    # after the email went out

Lists open roles that fit the member, pass their title rules, and were neither applied to
(--applied: Job IDs whose Sheet "Applied by" names them, one per line) nor emailed before
(data/state/emailed.json, {member id: {job id: date}}). Writes {"subject", "body" (plain text),
"html" (the same email for Gmail's htmlBody), "ids"};
"ids" is empty when there is nothing new, and then no email should be sent.
"""

import argparse
import html
import json
import re
import sys
import time
import tomllib
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from applier.filters import classify  # noqa: E402
from sheet_rows import TIER_LABEL, TYPE_LABEL, load, same_title, same_url  # noqa: E402

EMAILED = ROOT / "data" / "state" / "emailed.json"

# Pay pill colours per tier: (background, text).
PILL = {3: ("#e6f4ea", "#137333"), 2: ("#e8f0fe", "#1a56c4"), 1: ("#fef7e0", "#8a5a00"),
        0: ("#f1f3f4", "#5f6368"), -1: ("#f1f3f4", "#5f6368")}
MAX_ROLES = 70   # ~1.3 KB of HTML each; Gmail clips an email past ~100 KB
FONT = "font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;"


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


def text_body(m, n, stats, sections, names, tier, sheet):
    lines = [f"Hi {m['display']},", "",
             f"{n} role{'' if n == 1 else 's'} you can apply to (entry level, India, not applied yet).",
             stats, ""]
    i = 0
    for title, sub, js in sections:
        lines += [title.upper(), sub, "-" * 40, ""]
        for j in js:
            i += 1
            pay = TIER_LABEL.get(tier(j), "Not published")
            facts = " · ".join(x for x in ("Pay not published" if pay == "Not published" else pay,
                                           TYPE_LABEL.get(j.get("type"), ""), clean_location(j.get("location")),
                                           age(j)) if x)
            lines += [f"{i}. {j['company']}: {j['title']}", f"   {facts}", f"   Apply: {j['url']}", ""]
    lines += ["ASK FOR A REFERRAL FIRST",
              "If you know someone at " + ", ".join(names) + ", message them before you apply.", "",
              f"All roles are in the Sheet: {sheet}",
              "Put your name in Applied by there and the role won't be emailed again."]
    return "\n".join(lines)


def html_body(m, n, stats, sections, names, tier, sheet):
    # Inline styles only (Gmail drops most <style> rules); kept short so 60+ roles stay under
    # Gmail's ~100 KB clipping limit.
    e = html.escape

    def card(j):
        bg, fg = PILL.get(tier(j), PILL[0])
        pay = TIER_LABEL.get(tier(j), "Not published")
        pay = "Pay not published" if pay == "Not published" else pay
        meta = " &middot; ".join(e(x) for x in (TYPE_LABEL.get(j.get("type"), ""),
                                               clean_location(j.get("location")), age(j)) if x)
        url = e(j["url"])
        return f"""<tr><td style="padding:0 0 10px"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="border:1px solid #e3e6ea;border-left:4px solid {fg};border-radius:8px;background:#fff"><tr><td style="padding:12px 14px">
<div style="font-size:12px;color:#5f6368;font-weight:600;text-transform:uppercase">{e(j['company'])}</div>
<div style="font-size:16px;font-weight:600;margin:2px 0 6px"><a href="{url}" style="color:#202124;text-decoration:none">{e(j['title'])}</a></div>
<div style="font-size:13px;color:#5f6368;line-height:1.8;margin-bottom:10px"><span style="padding:1px 7px;border-radius:9px;background:{bg};color:{fg};font-weight:600">{e(pay)}</span>&nbsp; {meta}</div>
<a href="{url}" style="padding:6px 14px;background:#1a73e8;color:#fff;border-radius:6px;font-size:13px;font-weight:600;text-decoration:none">Apply</a>&nbsp;&nbsp; <a href="{e(referrer_url(j['company']))}" style="font-size:13px;color:#1a73e8;text-decoration:none">People you know there &rarr;</a>
</td></tr></table></td></tr>"""

    body = []
    for title, sub, js in sections:
        body.append(f"""<tr><td style="padding:20px 0 10px">
<div style="font-size:18px;font-weight:700;color:#202124">{e(title)} <span style="color:#5f6368;font-weight:400">({len(js)})</span></div>
<div style="font-size:13px;color:#5f6368;margin-top:2px">{e(sub)}</div></td></tr>""")
        body += [card(j) for j in js]

    preview = e(stats + ". Top: " + ", ".join(names[:4]))
    return f"""<!doctype html><html><head><meta charset="utf-8"></head><body style="margin:0;padding:0;background:#f4f6f8">
<div style="display:none;max-height:0;overflow:hidden">{preview}</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#f4f6f8"><tr><td align="center" style="padding:24px 12px">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:600px;{FONT}">
<tr><td style="padding:24px;background:#202124;border-radius:10px">
<div style="font-size:12px;color:#9aa0a6;letter-spacing:.6px;text-transform:uppercase">Applier &middot; {e(time.strftime('%d %b %Y'))}</div>
<div style="font-size:24px;font-weight:700;color:#fff;margin:8px 0 6px">Hi {e(m['display'])}, {n} role{'' if n == 1 else 's'} to apply to</div>
<div style="font-size:14px;color:#dadce0">Entry level, in India, and not applied to yet.</div>
<div style="font-size:14px;color:#8ab4f8;font-weight:600;margin-top:12px">{e(stats)}</div>
</td></tr>
{''.join(body)}
<tr><td style="padding:8px 0 0">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#fef7e0;border-radius:8px"><tr><td style="padding:16px">
<div style="font-size:15px;font-weight:700;color:#202124;margin-bottom:6px">Ask for a referral first</div>
<div style="font-size:14px;color:#3c4043;line-height:1.5">If you know someone at {e(', '.join(names))}, message them before you apply. Each role's &ldquo;People you know there&rdquo; link opens LinkedIn with your 1st and 2nd connections at that company.</div>
</td></tr></table></td></tr>
<tr><td align="center" style="padding:24px 0 8px">
<a href="{e(sheet)}" style="display:inline-block;padding:10px 20px;border:1px solid #1a73e8;color:#1a73e8;border-radius:6px;font-size:14px;font-weight:600;text-decoration:none">Open the Sheet</a>
<div style="font-size:12px;color:#80868b;margin-top:14px;line-height:1.5">Each role is emailed once. Put your name in the Sheet's Applied by column to keep it off later emails.<br>Sent by the Applier watcher after a scan.</div>
</td></tr></table></td></tr></table></body></html>"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--member", required=True)
    ap.add_argument("--applied", help="file of Job IDs this member already applied to")
    ap.add_argument("--out", help="where to write the digest JSON")
    ap.add_argument("--sent", help="a digest JSON that was emailed: record its ids")
    a = ap.parse_args()

    emailed = json.loads(EMAILED.read_text()) if EMAILED.exists() else {}
    if a.sent:
        mine = emailed.setdefault(a.member, {})
        today = time.strftime("%Y-%m-%d")
        for jid in json.loads(Path(a.sent).read_text())["ids"]:
            mine.setdefault(jid, today)
        EMAILED.write_text(json.dumps(emailed, indent=1, ensure_ascii=False))
        print(f"recorded {len(mine)} emailed roles for {a.member}")
        return
    if not a.out:
        sys.exit("pass --out FILE or --sent FILE")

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
    roles.sort(key=lambda j: (-tier(j), j["company"], j["title"]))
    roles = roles[:MAX_ROLES]   # the rest are not marked emailed, so the next digest has them
    top = [j for j in roles if any(re.search(p, j["title"], re.I) for p in prefer)]
    rest = [j for j in roles if j not in top]
    sections = [(t, sub, js) for t, sub, js in (
        ("Best fit for you", "Backend, full-stack and AI titles", top),
        ("Other SDE roles", "Still entry level and in India, just outside your focus", rest)) if js]

    n = len(roles)
    names = list(dict.fromkeys(short_company(j["company"]) for j in roles))
    by_pay = [short_company(j["company"]) for j in sorted(roles, key=lambda j: -tier(j))]
    lead = list(dict.fromkeys(by_pay))[:3]
    more = len(names) - len(lead)
    stats = [f"{len(top)} best fit" if top else "",
             f"{sum(tier(j) >= 2 for j in roles)} pay ₹20 LPA+",
             f"{sum(j.get('type') == 'intern' for j in roles)} internships"]
    stats = " · ".join(x for x in stats if x)
    out = {"subject": f"{n} SDE role{'' if n == 1 else 's'} to apply to: {', '.join(lead)}"
                      + (f" and {more} more" if more > 0 else ""),
           "body": text_body(m, n, stats, sections, names, tier, team["sheet"]["url"]),
           "html": html_body(m, n, stats, sections, names, tier, team["sheet"]["url"]),
           "ids": [j["id"] for j in roles]}
    Path(a.out).write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(f"{n} roles for {a.member} ({len(top)} match focus) -> {a.out}")


if __name__ == "__main__":
    main()
