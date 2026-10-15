"""Fetchers for public job-board APIs. Standard library only, so it runs anywhere.

Every fetcher returns a list of dicts:
    {"id", "title", "location", "url", "posted", "kind"}
where "id" is stable for the posting and "kind" is the employment type when the
board exposes one ("" otherwise).
"""

import json
import time
import urllib.error
import urllib.parse
import urllib.request

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"
TIMEOUT = 25


class FetchError(Exception):
    pass


def http(url, data=None, headers=None, retries=2):
    hdrs = {"User-Agent": UA, "Accept": "application/json"}
    if data is not None:
        data = json.dumps(data).encode()
        hdrs["Content-Type"] = "application/json"
    hdrs.update(headers or {})
    for attempt in range(retries + 1):
        try:
            req = urllib.request.Request(url, data=data, headers=hdrs)
            with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
                return json.loads(r.read().decode("utf-8", "replace"))
        except urllib.error.HTTPError as e:
            if e.code in (404, 400, 401, 403, 410, 422):
                raise FetchError(f"HTTP {e.code} {url}") from e
            if attempt == retries:
                raise FetchError(f"HTTP {e.code} {url}") from e
            if e.code == 429:
                time.sleep(8 * (attempt + 1))
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as e:
            if attempt == retries:
                raise FetchError(f"{type(e).__name__} {url}") from e
        time.sleep(1.5 * (attempt + 1))


def plain(html):
    """HTML (possibly entity-escaped, as Greenhouse sends it) to plain text."""
    import html as _h
    import re
    text = _h.unescape(_h.unescape(html or ""))
    text = re.sub(r"<(br|/p|/li|/h\d)[^>]*>", "\n", text, flags=re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    return re.sub(r"[ \t\xa0]+", " ", text).strip()


def _ts(ms):
    try:
        return time.strftime("%Y-%m-%d", time.gmtime(int(ms) / 1000))
    except (TypeError, ValueError):
        return ""


def greenhouse(cfg):
    slug = cfg["slug"]
    d = http(f"https://boards-api.greenhouse.io/v1/boards/{slug}/jobs")
    return [{
        "id": f"gh:{slug}:{j['id']}",
        "title": j.get("title", "").strip(),
        "location": (j.get("location") or {}).get("name", ""),
        "url": j.get("absolute_url", ""),
        "posted": (j.get("updated_at") or "")[:10],
        "kind": "",
    } for j in d.get("jobs", [])]


def lever(cfg):
    slug = cfg["slug"]
    host = "api.eu.lever.co" if cfg.get("region") == "eu" else "api.lever.co"
    d = http(f"https://{host}/v0/postings/{slug}?mode=json")
    out = []
    for j in d:
        cat = j.get("categories") or {}
        locs = cat.get("allLocations") or [cat.get("location", "")]
        lists = "\n".join(f"{x.get('text', '')}\n{plain(x.get('content', ''))}" for x in j.get("lists") or [])
        out.append({
            "id": f"lever:{slug}:{j['id']}",
            "title": j.get("text", "").strip(),
            "location": " / ".join(l for l in locs if l),
            "url": j.get("hostedUrl", ""),
            "posted": _ts(j.get("createdAt")),
            "kind": cat.get("commitment", "") or "",
            "_desc": "\n".join([j.get("descriptionPlain", ""), lists, j.get("additionalPlain", "")]),
        })
    return out


def ashby(cfg):
    slug = cfg["slug"]
    d = http(f"https://api.ashbyhq.com/posting-api/job-board/{slug}")
    out = []
    for j in d.get("jobs", []):
        locs = [j.get("location", "")] + [s.get("location", "") for s in j.get("secondaryLocations") or []]
        country = ((j.get("address") or {}).get("postalAddress") or {}).get("addressCountry", "")
        loc = " / ".join(l for l in locs if l)
        if country and country not in loc:
            loc = f"{loc} ({country})"
        out.append({
            "id": f"ashby:{slug}:{j['id']}",
            "title": j.get("title", "").strip(),
            "location": loc,
            "url": j.get("jobUrl", ""),
            "posted": (j.get("publishedAt") or "")[:10],
            "kind": j.get("employmentType", "") or "",
            "_desc": j.get("descriptionPlain", ""),
        })
    return out


def smartrecruiters(cfg):
    slug = cfg["slug"]
    out, offset = [], 0
    while True:
        d = http(f"https://api.smartrecruiters.com/v1/companies/{slug}/postings?country=in&limit=100&offset={offset}")
        for j in d.get("content", []):
            loc = j.get("location") or {}
            out.append({
                "id": f"sr:{slug}:{j['id']}",
                "title": j.get("name", "").strip(),
                "location": ", ".join(x for x in (loc.get("city"), loc.get("region"), "India") if x),
                "url": f"https://jobs.smartrecruiters.com/{slug}/{j['id']}",
                "posted": (j.get("releasedDate") or "")[:10],
                "kind": ((j.get("typeOfEmployment") or {}).get("label") or ""),
            })
        offset += 100
        if offset >= d.get("totalFound", 0) or offset >= 1000:
            return out


def workday(cfg):
    """cfg: host (e.g. nvidia.wd5.myworkdayjobs.com), tenant, site.
    Sweeps searchText 'India' (Workday's full-text search covers location), up to 1000 postings."""
    host, tenant, site = cfg["host"], cfg["tenant"], cfg["site"]
    api = f"https://{host}/wday/cxs/{tenant}/{site}/jobs"
    out, seen, offset = [], set(), 0
    for query in cfg.get("queries", ["India"]):
        offset = 0
        while offset < 1000:
            d = http(api, data={"appliedFacets": {}, "limit": 20, "offset": offset, "searchText": query})
            posts = d.get("jobPostings", [])
            for j in posts:
                path = j.get("externalPath", "")
                if path in seen:
                    continue
                seen.add(path)
                # externalPath looks like /job/India-Bengaluru/Title_JR123; it carries the primary location.
                primary = path.split("/")[2].replace("-", " ") if path.count("/") >= 3 else ""
                loc = j.get("locationsText", "")
                out.append({
                    "id": f"wd:{tenant}:{(j.get('bulletFields') or [path])[0]}",
                    "title": j.get("title", "").strip(),
                    "location": f"{primary} ({loc})" if primary and primary not in loc else loc,
                    "url": f"https://{host}/en-US/{site}{path}",
                    "posted": j.get("postedOn", ""),
                    "kind": "",
                    "_ref": path,
                })
            offset += 20
            if not posts or offset >= d.get("total", 0):
                break
    return out


def eightfold(cfg):
    """Eightfold PCSX search (Microsoft, PayPal, Qualcomm...). cfg: host, domain."""
    host, domain = cfg["host"], cfg["domain"]
    out, seen = [], set()
    for query in cfg.get("queries", ["intern", "graduate", "university", "college", "entry", "associate", "software engineer"]):
        start = 0
        while start < 200:
            q = urllib.parse.urlencode({"domain": domain, "query": query, "location": "India", "start": start})
            d = http(f"https://{host}/api/pcsx/search?{q}", retries=4)
            time.sleep(1.2)  # Eightfold rate-limits bursts (HTTP 429)
            posts = (d.get("data") or {}).get("positions", [])
            for j in posts:
                if j["id"] in seen:
                    continue
                seen.add(j["id"])
                out.append({
                    "id": f"ef:{domain}:{j.get('displayJobId') or j['id']}",
                    "title": j.get("name", "").strip(),
                    "location": " / ".join(j.get("locations") or []),
                    "url": f"https://{host}{j.get('positionUrl', '')}",
                    "posted": _ts((j.get("postedTs") or 0) * 1000),
                    "kind": "",
                    "_ref": j["id"],
                })
            start += len(posts) or 10
            if len(posts) < 10:
                break
    return out


def amazon(cfg):
    out, seen = [], set()
    for query in cfg.get("queries", ["university", "intern", "SDE I", "new grad", "software development engineer"]):
        for offset in range(0, 300, 100):
            q = urllib.parse.urlencode({"normalized_country_code[]": "IND", "base_query": query,
                                        "result_limit": 100, "offset": offset, "sort": "recent"})
            d = http(f"https://www.amazon.jobs/en/search.json?{q}")
            jobs = d.get("jobs", [])
            for j in jobs:
                if j["id_icims"] in seen:
                    continue
                seen.add(j["id_icims"])
                out.append({
                    "id": f"amazon:{j['id_icims']}",
                    "title": j.get("title", "").strip(),
                    "location": j.get("normalized_location") or j.get("location", ""),
                    "url": "https://www.amazon.jobs" + j.get("job_path", ""),
                    "posted": j.get("posted_date", ""),
                    "kind": j.get("job_schedule_type", "") or "",
                    "_desc": plain("\n".join([j.get("description", ""), j.get("basic_qualifications", ""),
                                              j.get("preferred_qualifications", "")])),
                })
            if len(jobs) < 100:
                break
    return out


FETCHERS = {
    "greenhouse": greenhouse,
    "lever": lever,
    "ashby": ashby,
    "smartrecruiters": smartrecruiters,
    "workday": workday,
    "eightfold": eightfold,
    "amazon": amazon,
}


def fetch(ats_cfg):
    kind = ats_cfg["type"]
    if kind not in FETCHERS:
        raise FetchError(f"no fetcher for {kind}")
    return FETCHERS[kind](ats_cfg)


def describe(ats_cfg, job):
    """Plain-text job description. Lever, Ashby and Amazon send it with the list;
    the other boards need one request per job."""
    if job.get("_desc"):
        return job["_desc"]
    kind = ats_cfg["type"]
    jid = job["id"].rsplit(":", 1)[-1]
    if kind == "greenhouse":
        d = http(f"https://boards-api.greenhouse.io/v1/boards/{ats_cfg['slug']}/jobs/{jid}")
        return plain(d.get("content", ""))
    if kind == "smartrecruiters":
        d = http(f"https://api.smartrecruiters.com/v1/companies/{ats_cfg['slug']}/postings/{jid}")
        secs = (d.get("jobAd") or {}).get("sections") or {}
        return plain("\n".join((s or {}).get("text", "") for s in secs.values()))
    if kind == "workday" and job.get("_ref"):
        d = http(f"https://{ats_cfg['host']}/wday/cxs/{ats_cfg['tenant']}/{ats_cfg['site']}{job['_ref']}")
        return plain((d.get("jobPostingInfo") or {}).get("jobDescription", ""))
    if kind == "eightfold" and job.get("_ref"):
        q = urllib.parse.urlencode({"position_id": job["_ref"], "domain": ats_cfg["domain"]})
        d = http(f"https://{ats_cfg['host']}/api/pcsx/position_details?{q}", retries=4)
        time.sleep(1.2)
        return plain((d.get("data") or {}).get("jobDescription", ""))
    return ""
