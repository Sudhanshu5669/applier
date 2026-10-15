#!/usr/bin/env python3
"""Find which public job board a company uses.

    python3 scripts/probe.py "Rubrik" "Tower Research Capital"
    python3 scripts/probe.py --slugs rubrik,towerresearchcapital
    python3 scripts/probe.py --seed seed.json --out results.json

Tries Greenhouse, Lever, Ashby and SmartRecruiters with slug variants of each name
and prints the boards that answer, with total and India job counts. Workday and
Eightfold boards can't be guessed from a name; find them from the careers page
(a myworkdayjobs.com or /api/pcsx URL) and add them to data/companies.json by hand.
"""

import argparse
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from applier import ats  # noqa: E402
from applier.filters import is_india  # noqa: E402

PROBE_TYPES = ["greenhouse", "lever", "ashby", "smartrecruiters"]


def variants(name):
    base = re.sub(r"\(.*?\)", "", name).lower().replace("&", "and")
    words = re.findall(r"[a-z0-9]+", base)
    drop = {"inc", "ltd", "limited", "group", "technologies", "technology", "labs", "india", "the", "pvt"}
    core = [w for w in words if w not in drop] or words
    out = ["".join(words), "-".join(words), "".join(core), "-".join(core), core[0]]
    return list(dict.fromkeys(v for v in out if v))


def try_board(kind, slug):
    try:
        jobs = ats.fetch({"type": kind, "slug": slug})
    except ats.FetchError:
        return None
    except Exception:  # noqa: BLE001 - a malformed board shouldn't stop the probe
        return None
    if not jobs:
        return None
    india = sum(1 for j in jobs if is_india(j["location"]))
    return {"type": kind, "slug": slug, "total": len(jobs), "india": india}


def probe(entry):
    slugs = entry.get("try") or variants(entry["name"])
    hits = []
    for kind in PROBE_TYPES:
        for slug in slugs:
            r = try_board(kind, slug)
            if r:
                hits.append(r)
                break
    return {"id": entry.get("id", slugs[0]), "name": entry["name"], "hits": hits}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("names", nargs="*")
    ap.add_argument("--slugs", help="comma-separated slugs to try for one company")
    ap.add_argument("--seed", help="JSON list of {id, name, try?: [slugs]}")
    ap.add_argument("--out")
    a = ap.parse_args()

    entries = [{"name": n} for n in a.names]
    if a.slugs:
        entries.append({"name": a.slugs.split(",")[0], "try": a.slugs.split(",")})
    if a.seed:
        entries += json.loads(Path(a.seed).read_text())
    with ThreadPoolExecutor(12) as pool:
        results = list(pool.map(probe, entries))
    for r in results:
        found = ", ".join(f"{h['type']}:{h['slug']} ({h['india']} India / {h['total']})" for h in r["hits"]) or "-"
        print(f"{r['name'][:34]:34} {found}")
    if a.out:
        Path(a.out).write_text(json.dumps(results, indent=1))


if __name__ == "__main__":
    main()
