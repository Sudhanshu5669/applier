"""Matching rules shared by the scanner and the probe. A profile can override the
keyword lists (see profiles/_template/profile.toml)."""

import re

INDIA_PLACES = [
    "india", "bengaluru", "bangalore", "pune", "gurugram", "gurgaon", "noida", "delhi", "mumbai",
    "navi mumbai", "thane", "chennai", "hyderabad", "kolkata", "ahmedabad", "gandhinagar", "jaipur",
    "chandigarh", "mohali", "panchkula", "kochi", "cochin", "trivandrum", "thiruvananthapuram",
    "coimbatore", "indore", "bhubaneswar", "mysore", "mysuru", "vadodara", "nagpur", "lucknow",
    "visakhapatnam", "goa",
]
# Workday/Eightfold sometimes write the country code alone: "IN", "Bengaluru, KA, IN".
_IN_CODE = re.compile(r"(^|[\s,(/])IN($|[\s,)/])")

# Titles that mean entry level (intern, new grad, 0-2 years).
DEFAULT_ENTRY = [
    r"\bintern(ship)?\b", r"\bgraduate\b", r"\bnew grad", r"\bgrad\b", r"\bcollege\b", r"\buniversity\b",
    r"\bcampus\b", r"\bfresher", r"\bentry[- ]level\b", r"\bearly career", r"\btrainee\b", r"\bapprentice",
    r"\b202[67]\b", r"\bengineer[- ]?(i|1)\b(?!i)", r"\bsde[- ]?(i|1)\b(?!i)", r"\bswe[- ]?(i|1)\b(?!i)",
    r"\bdeveloper[- ]?(i|1)\b(?!i)", r"\bassociate (software|engineer|sde|developer|product engineer)",
    r"\b(associate|junior|jr\.?) ", r"\b0\s*[-–to]+\s*[12]\s*(yrs|years)", r"\bnew analyst\b",
    r"\bmember of technical staff\b(?! ?(2|3|ii|iii|4))", r"\bmts\b(?! ?(2|3|ii|iii|4))", r"\bleadership development program",
]
DEFAULT_SENIOR = [
    r"\bsenior\b", r"\bsr\.?\b", r"\bstaff\b", r"\bprincipal\b", r"\blead\b", r"\bmanager\b", r"\bdirector\b",
    r"\bhead\b", r"\barchitect\b", r"\bvp\b", r"\bvice president\b", r"\b(ii|iii|iv)\b", r"\bleader\b", r"\btl\b",
    r"\b([2-9]|1\d)\s*\+?\s*(?:-|–|to)?\s*\d*\s*\+?\s*(yrs|years)", r"\bintermediate\b", r"\bl[4-9]\b",
    r"\bengineer[- ]?[2-5]\b", r"\bsde[- ]?[2-5]\b", r"\bphd\b", r"\bmba\b", r"\bdistinguished\b", r"\bfellow\b",
    r"\bexpert\b", r"\bspecialist\b", r"\bconsultant\b",
    r"\b(sde|swe)\s*[-–]\s*[2-5]\b", r"\b(pmts|smts|lmts)\b", r"\bfounding\b", r"\bcto\b", r"^experienced\b",
]
# Titles that are software/engineering work.
DEFAULT_TECH = [
    r"\bsoftware\b", r"\bengineer", r"\bdeveloper\b", r"\bsde\b", r"\bswe\b", r"\bbackend\b", r"\bback-end\b",
    r"\bfull[- ]?stack\b", r"\bplatform\b", r"\binfrastructure\b", r"\bsystems?\b", r"\bdistributed\b",
    r"\bml\b", r"\bmachine learning\b", r"\bai\b", r"\bgenai\b", r"\bllm\b", r"\bdata engineer", r"\bcompiler",
    r"\bquant(itative)? (developer|dev)\b", r"\btechnical staff\b", r"\bmts\b", r"\btechnology\b",
    r"\bproduct engineer\b", r"\bcloud\b", r"\bdevops\b", r"\bsre\b", r"\bsecurity engineer",
    r"\bprogrammer\b",  # Citi's entry developer title is "Applications Development Programmer Analyst"
]
DEFAULT_NONTECH = [
    r"\bnon[- ]?tech", r"\bquantitative research", r"\bresearch scientist\b", r"\baccount", r"\bfinance\b", r"\bsales\b", r"\bmarketing\b", r"\brecruit", r"\btalent (partner|manag|sourc|acquisition (partner|specialist|lead|coordinator|associate))", r"\bhr\b",
    r"\blegal\b", r"\bcounsel\b", r"\bproduct design", r"\bux\b", r"\bui designer", r"\bsupport engineer",
    r"\bcustomer\b", r"\bbusiness analyst\b", r"\bpayroll\b", r"\btax\b", r"\baudit", r"\bcompliance\b",
    r"\bhardware\b", r"\bphysical design\b", r"\bverification\b", r"\banalog\b", r"\brtl\b", r"\bvlsi\b",
    r"\bproduct manag", r"\bprogram manag", r"\bproject manag", r"\bcontent\b", r"\bwriter\b",
    r"\boperations\b", r"\bprocurement\b", r"\bsupply chain\b", r"\bmechanical\b", r"\belectrical\b",
    # Hardware and chip design.
    r"\b(hw|asic|dft|soc|pmic|silicon|thermal|validation|dv|cad|fpga|ic package|post ?si|analog|layout)\b",
    # QA, test and pre-sales roles.
    r"\bqa\b", r"\bsdet\b", r"\bin test\b", r"\btest(ing)? (development |automation )?engineer", r"\bsolutions? engineer",
    r"\bconsulting engineer", r"\bstrategist\b", r"\bpeople systems\b", r"\bbusiness systems?\b", r"\bworkday\b",
    r"\bon contract\b", r"\bresearcher\b",
    # Bank and finance operations roles whose titles mention a "Technology" desk or team.
    r"\bcredit\b", r"\b(market|operational|liquidity) risk\b", r"\brisk (analyst|associate|officer)\b", r"\bassistant\b",
    r"\bclient (service|support)\b", r"\bfund servic", r"\btrading services\b", r"\breference data\b",
    r"\bdocumentation\b", r"\bsurveillance\b", r"\bkyc\b", r"\baml\b", r"\bunderwrit", r"\bcollections\b",
    r"\binvestment bank", r"\bwealth (advisor|manager|planner)\b", r"\brelationship manager\b",
    # Plant, field and customer-facing engineering titles from manufacturers and SaaS sales teams.
    r"\bquality engineer", r"\bcost engineer", r"\bfea\b", r"\bconstruction\b", r"\bphotolithograph", r"\bfacilities\b",
    r"\bprocess (control|planner|engineer)", r"\bmechatronic", r"\bfield service", r"\bpre-?sales\b", r"\bgtm\b",
    r"\bevaluator\b", r"\bfilmmaker\b", r"\bintellectual property\b", r"\bworkplace\b", r"\btest equipment\b",
    r"\bequipment engineer", r"\bpackag(e|ing) (device|engineer)", r"\btechnical services?\b", r"\bdemo engineer",
    r"\bresident engineer", r"\bcost engineering\b",
]


def _any(patterns, text):
    return any(re.search(p, text, re.I) for p in patterns)


def is_india(location):
    loc = location or ""
    low = loc.lower()
    return any(p in low for p in INDIA_PLACES) or bool(_IN_CODE.search(loc))


def city_ok(location, exclude_cities):
    """True if at least one listed place is in India and not excluded.
    'Bengaluru / Hyderabad' passes with Hyderabad excluded; 'Hyderabad' alone does not."""
    if not is_india(location):
        return False
    if not exclude_cities:
        return True
    parts = [p.strip() for p in re.split(r"[/;|]| or |\band\b", location) if p.strip()]
    for part in parts or [location]:
        low = part.lower()
        if not is_india(part):
            continue
        if any(x.lower() in low for x in exclude_cities):
            continue
        return True
    # "India, Multiple Locations" style entries name no city, so let them through.
    return not any(x.lower() in location.lower() for x in exclude_cities) or "multiple" in location.lower()


def classify(title, prefs, early=False):
    """Sort a job title for one member: ("entry", type), ("maybe", type) or (None, reason).
    "maybe" is an engineering title that names no level, such as "Software Engineer - Cloud";
    the scanner decides those from the job description. early=True means the board itself
    filed the role as early career (Google's "Software Engineer II" is its new-grad level),
    so level words in the title are ignored."""
    t = (title or "").replace("_", " ")  # "IN_RBIN_Senior Engineer" must still read as senior
    entry = prefs.get("entry_patterns") or DEFAULT_ENTRY
    senior = prefs.get("senior_patterns") or DEFAULT_SENIOR
    tech = prefs.get("tech_patterns") or DEFAULT_TECH
    nontech = prefs.get("nontech_patterns") or DEFAULT_NONTECH
    if _any(nontech, t):
        return None, "non-tech"
    # A member can narrow titles further in team.toml (title_require / title_exclude).
    if prefs.get("title_require") and not _any(prefs["title_require"], t):
        return None, "not a role type this member wants"
    if _any(prefs.get("title_exclude", []), t):
        return None, "area this member excludes"
    if re.search(r"\b(phd|ph\.d|mba|postdoc\w*)\b", t, re.I):
        return None, "needs a PhD or MBA"
    grad = prefs.get("graduation_year")
    years = {int(y) for y in re.findall(r"\b(20[2-3]\d)\b", t)}
    if grad and years and max(years) < grad:
        return None, f"for the {max(years)} batch"
    if not _any(tech, t):
        return None, "not engineering"
    is_intern = bool(re.search(r"\bintern(ship)?\b|\btrainee\b|\bapprentice|\bco-?op\b", t, re.I))
    if _any(senior, t) and not is_intern and not early:
        return None, "senior"
    want = prefs.get("job_types", ["intern", "fulltime"])
    kind = "intern" if is_intern else "fulltime"
    if kind not in want:
        return None, f"{kind} not wanted"
    return ("entry" if _any(entry, t) or is_intern or early else "maybe"), kind


_YEARS = re.compile(
    r"(?:minimum|min\.?|at least|over)?\s*(\d{1,2})\s*(?:\+|plus)?\s*(?:-|–|to)?\s*(\d{1,2})?\s*\+?\s*"
    r"(?:years?|yrs?)(?:'|’)?\s*(?:of)?\s*(?:[\w/&,-]+\s){0,5}?(?:experience|exp\b|work|industry|professional)",
    re.I)
# "Experience : 3-6 years", "Experience Level: 3-5 Years", "Experience required: 5-6 Years".
_YEARS_LABEL = re.compile(
    r"experience(?:\s+(?:level|required))?\s*[:\-–]\s*(\d{1,2})\s*\+?\s*(?:-|–|to)?\s*(\d{1,2})?\s*\+?\s*(?:years?|yrs?)",
    re.I)
_FRESH = re.compile(
    r"\b(new grads?|new college grads?|university grads?|freshers?|fresh graduates?|recent graduates?|entry[- ]level|"
    r"0\s*(?:-|–|to)\s*[12]\s*(?:years?|yrs?)|no (?:prior )?experience (?:is )?required|early[- ]career (?:engineer|talent|program)|"
    r"campus hir\w*|graduating (?:in|students?|class)|university graduates?|recent grads?|final[- ]year students?)\b", re.I)
_BATCH = re.compile(
    r"(?:graduat\w*|batch|class of|passing out|pass[- ]?out|completion|degree)\D{0,40}?\b(20[2-3]\d)\b"
    r"(?:\s*(?:/|,|or|and|&|-|–)\s*(20[2-3]\d))?", re.I)


def experience_verdict(text, grad_year=None):
    """Judge a job description for a graduating student.
    Returns ("ok" | "reject" | "unclear", reason)."""
    if not text:
        return "unclear", "no description"
    if grad_year:
        years = set()
        for m in _BATCH.finditer(text):
            years.update(int(y) for y in m.groups() if y)
        plausible = {y for y in years if 2024 <= y <= 2030}
        if plausible and grad_year not in plausible:
            return "reject", f"for {'/'.join(map(str, sorted(plausible)))} graduates"
    # Use the largest stated minimum: "Bachelor's + 2 years OR Master's + 1 year" means 2 for a B.E.
    mins = [int(m.group(1)) for rx in (_YEARS, _YEARS_LABEL) for m in rx.finditer(text) if int(m.group(1)) <= 15]
    need = max(mins) if mins else None
    fresh = _FRESH.search(text)
    if fresh:
        return "ok", fresh.group(0).strip()
    if need is not None:
        return ("ok", f"{need} year{'' if need == 1 else 's'}") if need <= 1 else ("reject", f"asks for {need}+ years")
    return "unclear", "no experience level stated"
