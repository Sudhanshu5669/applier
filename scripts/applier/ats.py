"""Fetchers for public job-board APIs. Standard library only, so it runs anywhere.

Every fetcher returns a list of dicts:
    {"id", "title", "location", "url", "posted", "kind"}
where "id" is stable for the posting and "kind" is the employment type when the
board exposes one ("" otherwise).
"""

import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"
TIMEOUT = 25


class FetchError(Exception):
    pass


# During a Workday outage or maintenance window every board redirects to one of these
# (myworkdayjobs.com -> community.workday.com/maintenance-page or .../wday/drs/outage), or
# Cloudflare answers 521 (origin down). Without this the scan reports a JSONDecodeError per board.
DOWN_URL = re.compile(r"maintenance-page|/wday/drs/outage", re.I)
DOWN_PREFIX = "SITE DOWN"


def _down_error(url, final_url="", code=None):
    """A FetchError naming the outage, or None when the reply isn't a maintenance/outage page."""
    if DOWN_URL.search(final_url or "") or (code == 521 and "myworkdayjobs.com" in url):
        why = "maintenance/outage page" if DOWN_URL.search(final_url or "") else "HTTP 521"
        return FetchError(f"{DOWN_PREFIX} ({why}) {url}")
    return None


def http(url, data=None, headers=None, retries=2, raw=False):
    """GET (or POST JSON when data is given) and parse the JSON reply; raw=True returns the text."""
    hdrs = {"User-Agent": UA, "Accept": "text/html" if raw else "application/json"}
    if data is not None:
        data = json.dumps(data).encode()
        hdrs["Content-Type"] = "application/json"
    hdrs.update(headers or {})
    for attempt in range(retries + 1):
        try:
            req = urllib.request.Request(url, data=data, headers=hdrs)
            with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
                body = r.read().decode("utf-8", "replace")
                down = _down_error(url, r.geturl())
                if down:
                    raise down
                return body if raw else json.loads(body)
        except urllib.error.HTTPError as e:
            down = _down_error(url, e.geturl() or "", e.code)
            if down:
                raise down from e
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


def _workday_sites(cfg):
    """A tenant can run several career sites (Visa: "Visa" and "Visa_Talent_Portal" for interns).
    cfg "site" is the main one; optional "extra_sites" lists the others."""
    return [cfg["site"], *cfg.get("extra_sites", [])]


def workday(cfg):
    """cfg: host (e.g. nvidia.wd5.myworkdayjobs.com), tenant, site, optional extra_sites.
    Sweeps searchText 'India' (Workday's full-text search covers location), up to 1000 postings per site."""
    host, tenant = cfg["host"], cfg["tenant"]
    out, seen = [], set()
    for site in _workday_sites(cfg):
        out.extend(_workday_site(cfg, host, tenant, site, seen))
    return out


def _workday_site(cfg, host, tenant, site, seen):
    api = f"https://{host}/wday/cxs/{tenant}/{site}/jobs"
    out = []
    for query in cfg.get("queries", ["India"]):
        offset, total = 0, None
        while offset < 1000:
            d = http(api, data={"appliedFacets": {}, "limit": 20, "offset": offset, "searchText": query})
            # Workday sends `total` on the first page only (0 on every later page), so keep that one.
            if total is None:
                total = d.get("total", 0)
            posts = d.get("jobPostings", [])
            for j in posts:
                path = j.get("externalPath", "")
                if path in seen:
                    continue
                seen.add(path)
                # externalPath looks like /job/India-Bengaluru/Title_JR123; it carries the primary location.
                primary = path.split("/")[2].replace("-", " ") if path.count("/") >= 3 else ""
                loc = j.get("locationsText", "")
                # bulletFields[0] is the requisition id on most tenants, but a location on some
                # (Thomson Reuters, Motorola); fall back to the id at the end of the path.
                ref = (j.get("bulletFields") or [""])[0]
                if not re.fullmatch(r"[A-Za-z0-9_.-]*\d[A-Za-z0-9_.-]*", ref or ""):
                    ref = path.rsplit("_", 1)[-1] if "_" in path else path
                # A requisition can be on several sites under slightly different paths; keep the first.
                if f"wd:{tenant}:{ref}" in seen:
                    continue
                seen.add(f"wd:{tenant}:{ref}")
                rec = {
                    "id": f"wd:{tenant}:{ref}",
                    "title": j.get("title", "").strip(),
                    "location": f"{primary} ({loc})" if primary and primary not in loc else loc,
                    "url": f"https://{host}/en-US/{site}{path}",
                    "posted": j.get("postedOn", ""),
                    "kind": "",
                    "_ref": path,
                }
                if site != cfg["site"]:
                    rec["_site"] = site  # describe() must ask the site that lists it
                out.append(rec)
            offset += 20
            if not posts or offset >= total:
                break
    return out


def eightfold(cfg):
    """Eightfold PCSX search (Microsoft, PayPal, Qualcomm...). cfg: host, domain, and
    "api": "v2" for tenants still on the older /api/apply/v2 search (NetApp)."""
    host, domain = cfg["host"], cfg["domain"]
    if cfg.get("api") == "v2":
        return _eightfold_v2(cfg)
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


def _eightfold_v2(cfg):
    host, domain = cfg["host"], cfg["domain"]
    out, seen = [], set()
    for query in cfg.get("queries", ["intern", "graduate", "university", "entry", "associate", "software engineer"]):
        start = 0
        while start < 300:
            q = urllib.parse.urlencode({"domain": domain, "query": query, "location": "India", "start": start, "num": 50})
            d = http(f"https://{host}/api/apply/v2/jobs?{q}", retries=4)
            time.sleep(1.2)
            posts = d.get("positions", [])
            for j in posts:
                if j["id"] in seen:
                    continue
                seen.add(j["id"])
                out.append({
                    "id": f"ef:{domain}:{j.get('display_job_id') or j['id']}",
                    "title": (j.get("name") or "").strip(),
                    "location": " / ".join(j.get("locations") or [j.get("location", "")]),
                    "url": j.get("canonicalPositionUrl") or f"https://{host}/careers/job/{j['id']}",
                    "posted": _ts(int(j.get("t_create") or 0) * 1000),
                    "kind": "",
                    "_ref": j["id"],
                })
            start += len(posts)
            if not posts or start >= d.get("count", 0):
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


def google(cfg):
    """Google Careers. The results page embeds its data as JSON (AF_initDataCallback 'ds:1').
    Asks only for India early-career and intern levels, so every result is entry level by
    Google's own filter ("early": True); Google's new-grad title is "Software Engineer II"."""
    import re
    out, page = [], 1
    while page <= 25:
        q = urllib.parse.urlencode([("location", "India"), ("target_level", "EARLY"),
                                    ("target_level", "INTERN_AND_APPRENTICE"), ("page", page)])
        html = http(f"https://www.google.com/about/careers/applications/jobs/results/?{q}", raw=True)
        m = re.search(r"AF_initDataCallback\(\{key: 'ds:1', hash: '[^']*', data:(.*?), sideChannel: \{\}\}\);", html, re.S)
        if not m:
            raise FetchError("Google careers page layout changed (no ds:1 data)")
        d = json.loads(m.group(1))
        jobs, total = d[0] or [], d[2] or 0

        def text(x):
            return x[1] if isinstance(x, list) and len(x) > 1 and x[1] else ""
        for j in jobs:
            slug = re.sub(r"[^a-z0-9]+", "-", j[1].lower()).strip("-")
            out.append({
                "id": f"google:{j[0]}",
                "title": j[1].strip(),
                "location": " / ".join(loc[0] for loc in j[9] or [] if loc),
                "url": f"https://www.google.com/about/careers/applications/jobs/results/{j[0]}-{slug}",
                "posted": _ts((j[12] or [0])[0] * 1000),
                "kind": "",
                "early": True,
                "_desc": plain("\n".join([text(j[4]), text(j[3]), text(j[10])])),
            })
        if not jobs or page * 20 >= total:
            return out
        page += 1
    return out


def atlassian(cfg):
    """Atlassian's careers listing: every open role worldwide in one JSON list."""
    d = http("https://www.atlassian.com/endpoint/careers/listings")
    return [{
        "id": f"atlassian:{j['id']}",
        "title": j.get("title", "").strip(),
        "location": " / ".join(j.get("locations") or []),
        "url": (j.get("portalJobPost") or {}).get("portalUrl") or j.get("applyUrl", ""),
        "posted": ((j.get("portalJobPost") or {}).get("updatedDate") or "")[:10],
        "kind": j.get("type", "") or "",
        "_desc": plain("\n".join(j.get(k) or "" for k in ("overview", "responsibilities", "qualifications"))),
    } for j in d]


def oracle_hcm(cfg):
    """Oracle Recruiting Cloud (JPMorgan Chase, Texas Instruments, Akamai...). cfg: host, site
    (e.g. CX_1001), and key when the host is shared between companies. Runs a few keyword
    searches limited to India; describe() fetches each description."""
    host, site = cfg["host"], cfg["site"]
    tag = cfg.get("key") or host.split(".")[0]
    out, seen = [], set()
    for kw in cfg.get("queries", ["software", "engineer", "developer", "graduate", "intern", "analyst", "associate"]):
        offset = 0
        while offset < 500:
            finder = (f'findReqs;siteNumber={site},limit=25,offset={offset},keyword="{kw}",'
                      f'location="India",sortBy=POSTING_DATES_DESC')
            url = (f"https://{host}/hcmRestApi/resources/latest/recruitingCEJobRequisitions?onlyData=true"
                   f"&expand=requisitionList.secondaryLocations&finder={urllib.parse.quote(finder, safe='=;,')}")
            items = http(url).get("items") or [{}]
            reqs = items[0].get("requisitionList") or []
            for r in reqs:
                if r["Id"] in seen:
                    continue
                seen.add(r["Id"])
                locs = [r.get("PrimaryLocation", "")] + [s.get("Name", "") for s in r.get("secondaryLocations") or []]
                out.append({
                    "id": f"ohcm:{tag}:{r['Id']}",
                    "title": (r.get("Title") or "").strip(),
                    "location": " / ".join(l for l in locs if l),
                    "url": f"https://{host}/hcmUI/CandidateExperience/en/sites/{site}/job/{r['Id']}",
                    "posted": r.get("PostedDate") or "",
                    "kind": r.get("JobSchedule") or "",
                    "_ref": r["Id"],
                })
            offset += 25
            if len(reqs) < 25:
                break
    return out


def rippling(cfg):
    """Rippling ATS boards (ats.rippling.com/<slug>/jobs), Rippling's own and its customers'."""
    slug = cfg["slug"]
    out, page = [], 0
    while page < 60:
        d = http(f"https://ats.rippling.com/api/v2/board/{slug}/jobs?page={page}")
        for j in d.get("items", []):
            locs = j.get("locations") or []
            out.append({
                "id": f"rippling:{slug}:{j['id']}",
                "title": (j.get("name") or "").strip(),
                "location": " / ".join(f"{l.get('name', '')}, {l.get('country', '')}".strip(", ") for l in locs),
                "url": j.get("url", ""),
                "posted": "",
                "kind": "",
            })
        page += 1
        if page >= d.get("totalPages", 0):
            return out
    return out


def jibe(cfg):
    """iCIMS Jibe career sites (careers.amd.com): /api/jobs with a location filter."""
    host = cfg["host"]
    tag = cfg.get("key") or host.split(".")[-2]
    out, page = [], 1
    while page <= 20:
        q = urllib.parse.urlencode({"location": "India", "page": page, "limit": 100})
        d = http(f"https://{host}/api/jobs?{q}")
        for item in d.get("jobs", []):
            j = item.get("data") or {}
            out.append({
                "id": f"jibe:{tag}:{j.get('req_id') or j.get('slug')}",
                "title": (j.get("title") or "").strip(),
                "location": j.get("full_location") or ", ".join(x for x in (j.get("city"), j.get("country")) if x),
                "url": f"https://{host}/careers-home/jobs/{j.get('slug')}",
                "posted": (j.get("posted_date") or "")[:10],
                "kind": j.get("employment_type") or "",
                "_desc": plain("\n".join(j.get(k) or "" for k in ("description", "qualifications", "responsibilities"))),
            })
        if page * 100 >= d.get("totalCount", 0):
            return out
        page += 1
    return out


def ibm(cfg):
    """IBM careers search API (www-api.ibm.com/search/api/v2). Asks only for India roles IBM tags
    "Entry Level" or "Internship", so every result is entry level by IBM's own filter ("early": True):
    job pages sit behind a bot check, so descriptions can't be read to judge the rest. The API's
    description is a ~250-character teaser, kept as the description."""
    out = []
    for level in cfg.get("levels", ["Entry Level", "Internship"]):
        start = 0
        while start < 1000:
            d = http("https://www-api.ibm.com/search/api/v2", {
                "appId": "careers", "scopes": ["careers2"], "lang": "zz", "size": 100, "from": start,
                "query": {"bool": {"must": [], "filter": [{"term": {"field_keyword_05": "India"}},
                                                          {"term": {"field_keyword_18": level}}]}},
                "_source": ["title", "url", "description", "field_keyword_17", "field_keyword_18", "field_keyword_19"]})
            hits = (d.get("hits") or {}).get("hits") or []
            for h in hits:
                j = h["_source"]
                jid = urllib.parse.parse_qs(urllib.parse.urlparse(j["url"]).query).get("jobId", [h["_id"][:16]])[0]
                out.append({
                    "id": f"ibm:{jid}",
                    "title": (j.get("title") or "").strip(),
                    "location": j.get("field_keyword_19") or "India",
                    "url": j["url"],
                    "posted": "",
                    "kind": "intern" if level == "Internship" else "",
                    "early": True,
                    "_desc": plain(j.get("description") or ""),
                })
            if len(hits) < 100:
                break
            start += 100
    return out


FETCHERS = {
    "ibm": ibm,
    "jibe": jibe,
    "rippling": rippling,
    "oracle_hcm": oracle_hcm,
    "google": google,
    "atlassian": atlassian,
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
        site = job.get("_site") or ats_cfg["site"]
        d = http(f"https://{ats_cfg['host']}/wday/cxs/{ats_cfg['tenant']}/{site}{job['_ref']}")
        return plain((d.get("jobPostingInfo") or {}).get("jobDescription", ""))
    if kind == "rippling":
        d = http(f"https://ats.rippling.com/api/v2/board/{ats_cfg['slug']}/jobs/{jid}")
        desc = d.get("description") or {}
        return plain("\n".join(v for v in desc.values() if isinstance(v, str)) if isinstance(desc, dict) else str(desc))
    if kind == "oracle_hcm" and job.get("_ref"):
        finder = urllib.parse.quote(f'ById;Id="{job["_ref"]}",siteNumber={ats_cfg["site"]}', safe="=;,")
        d = http(f"https://{ats_cfg['host']}/hcmRestApi/resources/latest/recruitingCEJobRequisitionDetails"
                 f"?expand=all&onlyData=true&finder={finder}")
        r = (d.get("items") or [{}])[0]
        return plain("\n".join(r.get(k) or "" for k in
                               ("ExternalDescriptionStr", "ExternalQualificationsStr", "ExternalResponsibilitiesStr")))
    if kind == "eightfold" and job.get("_ref") and ats_cfg.get("api") == "v2":
        q = urllib.parse.urlencode({"domain": ats_cfg["domain"]})
        d = http(f"https://{ats_cfg['host']}/api/apply/v2/jobs/{job['_ref']}?{q}", retries=4)
        time.sleep(1.2)
        return plain(d.get("job_description", ""))
    if kind == "eightfold" and job.get("_ref"):
        q = urllib.parse.urlencode({"position_id": job["_ref"], "domain": ats_cfg["domain"]})
        d = http(f"https://{ats_cfg['host']}/api/pcsx/position_details?{q}", retries=4)
        time.sleep(1.2)
        return plain((d.get("data") or {}).get("jobDescription", ""))
    return ""
