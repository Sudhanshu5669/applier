#!/usr/bin/env python3
"""Print the job description for a Job ID from the sheet (or data/state/jobs.json).

    python3 scripts/jd.py gh:rubrik:8258200
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from applier import ats  # noqa: E402


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    jid = sys.argv[1]
    state = json.loads((ROOT / "data" / "state" / "jobs.json").read_text(encoding="utf-8"))
    manual = {j["id"]: j for j in json.loads((ROOT / "data" / "manual_jobs.json").read_text(encoding="utf-8"))}
    last_scan = ROOT / "data" / "state" / "last_scan.json"
    review = {j["id"]: j for j in json.loads(last_scan.read_text(encoding="utf-8")).get("review", [])} if last_scan.exists() else {}
    job = state.get(jid) or manual.get(jid) or review.get(jid)
    if not job:
        sys.exit(f"unknown job id {jid}")
    companies = {c["id"]: c for c in json.loads((ROOT / "data" / "companies.json").read_text(encoding="utf-8"))}
    c = companies.get(job["company_id"], {})
    print(f"{job['company']} | {job['title']} | {job.get('location', '')}\n{job['url']}\n")
    if jid.startswith("manual:") or not c.get("ats"):
        print("(no API description; open the link above with WebFetch)")
        return
    text = ats.describe(c["ats"], job)
    if not text:
        # Some boards send the description only with the job list (Lever, Ashby, Amazon, Google,
        # Atlassian) or need an internal reference the scan doesn't keep; refetch the list.
        for j in ats.fetch(c["ats"]):
            if j["id"] == jid:
                text = ats.describe(c["ats"], {**job, **j})
                break
    print(text or "(empty description; open the link above with WebFetch)")


if __name__ == "__main__":
    main()
