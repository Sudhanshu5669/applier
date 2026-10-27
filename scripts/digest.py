#!/usr/bin/env python3
"""Build the email digest of open roles for one member (team.toml `email_digest = true`).

    python3 scripts/digest.py --member sudhanshu --applied applied.txt --out digest.json
    python3 scripts/digest.py --member sudhanshu --sent digest.json    # after the email went out

Lists open roles that fit the member, pass their title rules, and were neither applied to
(--applied: Job IDs whose Sheet "Applied by" names them, one per line) nor emailed before
(data/state/emailed.json, {member id: {job id: date}}). Writes {"subject", "body", "ids"};
"ids" is empty when there is nothing new, and then no email should be sent.
"""

import argparse
import json
import re
import sys
import time
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from applier.filters import classify  # noqa: E402
from sheet_rows import TIER_LABEL, TYPE_LABEL, load, same_title, same_url  # noqa: E402

EMAILED = ROOT / "data" / "state" / "emailed.json"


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
    top = [j for j in roles if any(re.search(p, j["title"], re.I) for p in prefer)]
    rest = [j for j in roles if j not in top]

    def block(js, start):
        out = []
        for i, j in enumerate(js, start):
            facts = " · ".join(x for x in (j.get("location", ""), TYPE_LABEL.get(j.get("type"), ""),
                                           TIER_LABEL.get(tier(j), "Not published")) if x)
            out += [f"{i}. {j['company']}: {j['title']}", f"   {facts}", f"   {j['url']}", ""]
        return out

    today = time.strftime("%Y-%m-%d")
    n = len(roles)
    lines = [f"Hi {m['display']},", "",
             f"The Applier watcher found {n} role{'' if n == 1 else 's'} you can apply to "
             f"(entry level, India, SDE-type).", ""]
    if top:
        lines += ["MATCHES YOUR FOCUS (backend, full-stack, AI)", ""] + block(top, 1)
    if rest:
        lines += ["OTHER SDE ROLES", ""] + block(rest, len(top) + 1)
    names = sorted({j["company"] for j in roles})
    lines += ["REFERRALS",
              "You can ask for a referral for any of these. If a colleague or friend works at one of",
              "these companies, ask them before you apply:", "  " + ", ".join(names), "",
              f"Everything is also in the Sheet: {team['sheet']['url']}"]
    out = {"subject": f"Applier: {n} role{'' if n == 1 else 's'} to apply to, ask for referrals ({today})",
           "body": "\n".join(lines), "ids": [j["id"] for j in roles]}
    Path(a.out).write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(f"{n} roles for {a.member} ({len(top)} match focus) -> {a.out}")


if __name__ == "__main__":
    main()
