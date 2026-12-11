"""Tailor studio backend: paste a JD, see which projects to show, edit the resume visually, download it.

The resume is held as a small JSON document (sections > entries > bullets, skills as chips) that the
page edits with drag and drop. `parse` turns a Jake-layout .tex into that document, `render` turns it back
into .tex, and Tectonic builds the PDF. Everything is written under me/ (personal, git-ignored).

Text fields are edited as light markup (**bold**, *italic*) and converted to LaTeX here. A field whose LaTeX
would not survive the round trip is kept as raw LaTeX (`raw: true`) so nothing is ever silently changed.

Rules this module keeps (CLAUDE.md): evidence or nothing (added projects come with a draft bullet built only
from the repo's own description, flagged `draft` until the person edits it; a skill outside the base resume and
`defendable_skills` is reported as a gap, never added on its own) and one person only (me/).
"""

from __future__ import annotations

import json
import re
import threading
import time
import uuid
from pathlib import Path

from . import jobs as jobsmod
from . import resume as resumemod
from . import taxonomy
from .config import ME, P, Config
from .match import GENERIC
from .crawl import resume as rparse
from .util import read_json, slug, write_json

STUDIO = ME / "studio"          # drafts: <id>.json (doc + JD), <id>.tex/.pdf (last build)
_LOCK = threading.Lock()        # one Tectonic build at a time

PROJECT_HEAD = re.compile(r"^\\textbf\{(?P<name>.+?)\}\s*\|\s*\\emph\{(?P<stack>.*)\}$", re.DOTALL)
SKILL_LINE = re.compile(r"^\\textbf\{(?P<cat>[^{}]+?):\}\s*(?P<items>.*)$", re.DOTALL)
TOKEN = re.compile(r"\\(section|resumeSubheading|resumeProjectHeading|resumeItem|resumeGroupLabel)\b")


# ---- LaTeX <-> markup ---------------------------------------------------------------------------

def _group(s: str, i: int) -> int:
    """Index just past the {...} group opening at s[i] (balanced), or -1."""
    if i >= len(s) or s[i] != "{":
        return -1
    depth, j = 0, i
    while j < len(s):
        c = s[j]
        if c == "\\":
            j += 2
            continue
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return j + 1
        j += 1
    return -1


def tex2md(t: str) -> str:
    """LaTeX -> markup: \\textbf{x} -> **x**, \\emph{x} -> *x*, \\% -> %, $\\sim$ -> ~; other commands stay as LaTeX."""
    out, i = [], 0
    while i < len(t):
        for cmd, mark in (("\\textbf", "**"), ("\\emph", "*"), ("\\textit", "*")):
            if t.startswith(cmd + "{", i):
                end = _group(t, i + len(cmd))
                if end > 0:
                    out.append(mark + tex2md(t[i + len(cmd) + 1:end - 1]) + mark)
                    i = end
                    break
        else:
            if t.startswith("$\\sim$", i):
                out.append("~")
                i += 6
            elif t[i] == "\\" and i + 1 < len(t) and t[i + 1] in "%&#_$":
                out.append(t[i + 1])
                i += 2
            elif t[i] == "\\" and i + 1 < len(t) and t[i + 1].isalpha():
                m = re.match(r"\\[A-Za-z]+", t[i:])
                end = i + m.end()
                while end < len(t) and t[end] == "{":
                    g = _group(t, end)
                    if g < 0:
                        break
                    end = g
                out.append(t[i:end])
                i = end
            else:
                out.append(t[i])
                i += 1
    return "".join(out)


def md2tex(m: str) -> str:
    """Markup -> LaTeX (inverse of tex2md). Commands and their {args} pass through; plain % & # _ are escaped."""
    out, i = [], 0
    while i < len(m):
        c = m[i]
        if m.startswith("**", i):
            j = m.find("**", i + 2)
            if j > 0:
                out.append("\\textbf{" + md2tex(m[i + 2:j]) + "}")
                i = j + 2
                continue
        if c == "*" and i + 1 < len(m) and not m[i + 1].isspace():
            j = m.find("*", i + 1)
            if j > i + 1 and not m[j - 1].isspace():
                out.append("\\emph{" + md2tex(m[i + 1:j]) + "}")
                i = j + 1
                continue
        if c == "\\" and i + 1 < len(m) and m[i + 1].isalpha():
            mm = re.match(r"\\[A-Za-z]+", m[i:])
            end = i + mm.end()
            while end < len(m) and m[end] == "{":
                g = _group(m, end)
                if g < 0:
                    break
                end = g
            out.append(m[i:end])
            i = end
        elif c == "\\" and i + 1 < len(m):
            out.append(m[i:i + 2])
            i += 2
        elif c == "~":
            out.append("$\\sim$")
            i += 1
        elif c in "%&#_":
            out.append("\\" + c)
            i += 1
        elif c == "$":
            out.append("\\$")
            i += 1
        else:
            out.append(c)
            i += 1
    return "".join(out)


def _field(raw: str) -> tuple[str, bool]:
    """(text to edit, raw?) for a LaTeX fragment: markup if it converts back exactly, else the LaTeX itself."""
    md = tex2md(raw)
    return (md, False) if md2tex(md) == raw else (raw, True)


def _tex(text: str, raw: bool) -> str:
    return text if raw else md2tex(text)


def _id(prefix: str) -> str:
    return f"{prefix}{uuid.uuid4().hex[:8]}"


# ---- tex -> document ----------------------------------------------------------------------------

def _split_top(text: str) -> list[str]:
    from .resumes_ui import _split_top_level
    return _split_top_level(text)


def parse(tex: str) -> dict:
    """Jake-layout .tex -> {"head", "preamble", "sections": [...]}. Unknown content is reported in `warnings`."""
    d0 = tex.find("\\begin{document}")
    pre = tex[:d0] if d0 >= 0 else ""
    start = d0 + len("\\begin{document}") if d0 >= 0 else 0
    end = tex.rfind("\\end{document}")
    end = end if end > start else len(tex)
    body = tex[start:end]
    first = TOKEN.search(body)
    head = body[:first.start()].strip() if first else body.strip()

    sections: list[dict] = []
    sec = ent = None
    i = first.start() if first else len(body)
    while True:
        m = TOKEN.search(body, i)
        if not m:
            break
        cmd = m.group(1)
        if cmd == "section":
            a, i = rparse._args(body, m.end(), 1)
            sec = {"id": _id("s"), "title": a[0].strip(), "kind": "entries", "items": []}
            sections.append(sec)
            ent = None
        elif cmd in ("resumeSubheading", "resumeProjectHeading"):
            n = 4 if cmd == "resumeSubheading" else 2
            a, i = rparse._args(body, m.end(), n)
            a = [x.strip() for x in a]
            e = {"id": _id("e"), "type": "entry", "cmd": "sub" if n == 4 else "proj", "items": []}
            pm = PROJECT_HEAD.match(a[0]) if n == 2 else None
            if pm:
                (e["name"], r1), (e["stack"], r2), (e["tail"], r3) = (
                    _field(pm["name"]), _field(pm["stack"]), _field(a[1]))
                e["raw"] = r1 or r2 or r3
                if e["raw"]:  # keep one rawness flag per entry: store all three as LaTeX
                    e["name"], e["stack"], e["tail"] = pm["name"], pm["stack"], a[1]
            else:
                fs = [_field(x) for x in a]
                e["head"] = [f[0] for f in fs]
                e["raw"] = any(f[1] for f in fs)
                if e["raw"]:
                    e["head"] = a
            if sec is None:
                sec = {"id": _id("s"), "title": "Body", "kind": "entries", "items": []}
                sections.append(sec)
            sec["items"].append(e)
            ent = e
        elif cmd == "resumeGroupLabel":
            a, i = rparse._args(body, m.end(), 1)
            txt, raw = _field(a[0].strip())
            (ent["items"] if ent else sec["items"]).append({"id": _id("g"), "type": "group", "text": txt, "raw": raw})
        else:  # resumeItem
            a, i = rparse._args(body, m.end(), 1)
            r = a[0].strip()
            if ent is None:  # a skills line
                sec["kind"] = "skills"
                sm = SKILL_LINE.match(r)
                if sm:
                    sec["items"].append({"id": _id("k"), "type": "skillline", "cat": tex2md(sm["cat"].strip()),
                                         "chips": [tex2md(c) for c in _split_top(sm["items"])]})
                else:
                    txt, raw = _field(r)
                    sec["items"].append({"id": _id("k"), "type": "rawline", "text": txt, "raw": raw})
            else:
                txt, raw = _field(r)
                ent["items"].append({"id": _id("b"), "type": "bullet", "text": txt, "raw": raw})
    doc = {"head": head, "preamble": pre.strip() or "%%PREAMBLE%%", "sections": sections}
    return doc


# ---- document -> tex ----------------------------------------------------------------------------

def _entry_tex(e: dict) -> str:
    r = bool(e.get("raw"))
    if e["cmd"] == "proj" and "name" in e:
        head = f"\\textbf{{{_tex(e['name'], r)}}} | \\emph{{{_tex(e['stack'], r)}}}"
        lines = [f"  \\resumeProjectHeading{{{head}}}{{{_tex(e.get('tail', ''), r)}}}"]
    elif e["cmd"] == "proj":
        lines = [f"  \\resumeProjectHeading{{{_tex(e['head'][0], r)}}}{{{_tex(e['head'][1], r)}}}"]
    else:
        h = [_tex(x, r) for x in e["head"]]
        lines = ["  \\resumeSubheading", f"    {{{h[0]}}}{{{h[1]}}}", f"    {{{h[2]}}}{{{h[3]}}}"]
    items = [it for it in e["items"] if it["type"] in ("bullet", "group")]
    if any(it["type"] == "bullet" for it in items):
        lines.append("  \\resumeItemListStart")
        for it in items:
            tag = "resumeGroupLabel" if it["type"] == "group" else "resumeItem"
            lines.append(f"    \\{tag}{{{_tex(it['text'], it.get('raw', False))}}}")
        lines.append("  \\resumeItemListEnd")
    return "\n".join(lines)


def render(doc: dict) -> str:
    out = [doc.get("preamble") or "%%PREAMBLE%%", "\\begin{document}", "", doc.get("head", ""), ""]
    for s in doc["sections"]:
        if not s["items"] or (s["kind"] == "entries" and not any(i["type"] == "entry" for i in s["items"])):
            continue
        out += [f"\\section{{{s['title']}}}", "\\resumeSubHeadingListStart"]
        if s["kind"] == "skills":
            for it in s["items"]:
                if it["type"] == "skillline":
                    chips = ", ".join(md2tex(c) for c in it["chips"] if c.strip())
                    out.append(f"  \\resumeItem{{\\textbf{{{md2tex(it['cat'])}:}} {chips}}}")
                elif it["type"] == "rawline":
                    out.append(f"  \\resumeItem{{{_tex(it['text'], it.get('raw', False))}}}")
        else:
            blocks = [_entry_tex(e) for e in s["items"] if e["type"] == "entry"]
            out.append("\n\n".join(blocks))
        out += ["\\resumeSubHeadingListEnd", ""]
    out.append("\\end{document}")
    return "\n".join(out) + "\n"


def _canon(tex: str) -> str:
    return re.sub(r"\s+", "", re.sub(r"(?m)^\s*%.*$", "", tex))


def roundtrip_ok(tex: str) -> bool:
    """True if parse -> render reproduces the file (ignoring whitespace), i.e. the studio loses nothing."""
    return _canon(render(parse(tex))) == _canon(tex)


# ---- text helpers over the document -------------------------------------------------------------

def entry_label(e: dict) -> str:
    return e["name"] if "name" in e else " | ".join(x for x in e["head"][:3:2] if x)


def entry_text(e: dict) -> str:
    head = [e["name"], e["stack"]] if "name" in e else e["head"]
    parts = [tex2md(x) if e.get("raw") else x for x in head]
    parts += [tex2md(i["text"]) if i.get("raw") else i["text"] for i in e["items"] if i["type"] == "bullet"]
    return re.sub(r"[*~]", "", "\n".join(parts))


def doc_text(doc: dict) -> str:
    chunks = [doc.get("head", "")]
    for s in doc["sections"]:
        for it in s["items"]:
            if it["type"] == "entry":
                chunks.append(entry_text(it))
            elif it["type"] == "skillline":
                chunks.append(" ".join(it["chips"]))
            elif it["type"] == "rawline":
                chunks.append(it["text"])
    return "\n".join(chunks)


def _plain(text: str, raw: bool = False) -> str:
    return re.sub(r"[*~]", "", tex2md(text) if raw else text)


def person_name(doc: dict) -> str:
    m = re.search(r"\\resumeName\{([^}]*)\}", doc.get("head", ""))
    return m.group(1).strip() if m else ""


# ---- loading the base resume + candidate projects ------------------------------------------------

def _profile() -> dict:
    return read_json(P.profile / "profile.json", {}) or {}


def _resume_projects(prof: dict) -> dict[str, dict]:
    """slug(title) -> profile project, for matching resume entries to their GitHub evidence."""
    return {slug(p["title"], 40): p for p in prof.get("projects", [])}


def _find_profile_project(label: str, by_slug: dict[str, dict]) -> dict | None:
    s = slug(label, 40)
    if s in by_slug:
        return by_slug[s]
    for k, p in by_slug.items():
        if k and (k in s or s in k) and min(len(k), len(s)) >= 5:
            return p
    return None


def _repo_description(p: dict) -> str:
    s = p.get("summary", "")
    s = re.sub(r"^[^:]*:\s*", "", s, count=1)           # drop "name:" prefix
    s = re.split(r"\.\s+(Stack|Languages):", s, maxsplit=1)[0].strip().rstrip(".")
    return "" if re.fullmatch(r"(?i)no description( provided)?", s) else s


def bench_projects(cfg: Config, doc: dict, limit: int = 14) -> list[dict]:
    """GitHub projects not on the resume, as ready-to-drop entries with one draft bullet from the repo's own words."""
    prof = _profile()
    on = {slug(entry_label(e), 40) for s in doc["sections"] for e in s["items"] if e["type"] == "entry"}
    out = []
    for p in sorted(prof.get("projects", []), key=lambda x: -x.get("score", 0)):
        if p.get("on_resume") or p.get("source") != "github" or slug(p["title"], 40) in on:
            continue
        if p.get("loc", 0) < 300 and not _repo_description(p):
            continue
        desc = _repo_description(p)
        stack = ", ".join([s for s in p.get("skills", []) if s not in ("Backend", "Frontend", "Full-Stack", "Git")][:6])
        name = re.sub(r"[-_]+", " ", p["title"]).strip().title() if p["title"].islower() else p["title"]
        e = {"id": _id("e"), "type": "entry", "cmd": "proj", "raw": False, "name": name, "stack": stack, "tail": "",
             "items": [], "source": {"title": p["title"], "url": p.get("url", ""), "loc": p.get("loc", 0),
                                     "stars": p.get("stars", 0), "key": p["key"]}}
        facts = f"Built {name} with {stack}" if stack else f"Built {name}"
        if p.get("loc"):
            facts += f" ({p['loc']:,} lines of code)"
        e["items"].append({"id": _id("b"), "type": "bullet", "raw": False, "draft": True,
                           "text": (desc[0].upper() + desc[1:] + "." if desc else facts + ".")})
        out.append(e)
        if len(out) >= limit:
            break
    return out


def load_base(cfg: Config, name: str = "") -> dict:
    src = cfg.base_resume
    if not src.exists():
        raise FileNotFoundError(f"no base resume at {src}")
    tex = src.read_text(encoding="utf-8")
    doc = parse(tex)
    warn = [] if roundtrip_ok(tex) else ["The base resume has content the studio can't round-trip; check the preview."]
    return {"doc": doc, "bench": bench_projects(cfg, doc), "warnings": warn, "name": person_name(doc)}


# ---- analysis -----------------------------------------------------------------------------------

def _encoder(cfg: Config):
    try:
        from .embed import Encoder
        enc = Encoder(cfg)
        enc._session  # noqa: B018  (fails fast if the ONNX model is missing)
        return enc
    except Exception:
        return None


def _cal(x: float, lo: float, hi: float) -> float:
    return float(min(1.0, max(0.0, (x - lo) / (hi - lo))))


def analyze(cfg: Config, jd: str, doc: dict, bench: list[dict] | None = None) -> dict:
    """Score every project / experience on the resume (and bench) against the posting; rank bullets and skills."""
    jd = jd.strip()
    if len(jd) < 40:
        raise ValueError("Paste the job description (at least a few lines).")
    reqs = jobsmod.requirements(jd)
    if not reqs:
        reqs = [{"text": ln.strip(), "section": "other", "weight": 0.7, "skills": sorted(taxonomy.find_in_text(ln)),
                 "verifiable": True} for ln in jd.splitlines() if len(ln.strip()) > 30][:30]
    jd_sk = jobsmod.job_skills(reqs, jd)
    prof = _profile()
    strength = {s["name"]: s["strength"] for s in prof.get("skills", [])}
    defendable = {taxonomy.canonical(s) or s for s in cfg.defendable_skills}
    never = {taxonomy.canonical(s) or s for s in cfg.never_claim}
    by_slug = _resume_projects(prof)
    sk_total = sum(jd_sk.values()) or 1.0

    blocks: list[tuple[dict, str, bool, str]] = []   # (entry, section title, on_resume, section kind)
    for s in doc["sections"]:
        for e in s["items"]:
            if e["type"] == "entry" and s["title"].lower() not in ("education",):
                blocks.append((e, s["title"], True, s["title"]))
    for e in bench or []:
        if not e.get("stash"):
            blocks.append((e, "Projects", False, "Projects"))

    enc = _encoder(cfg)
    lo, hi = float(cfg.embed.get("sim_low", 0.5)), float(cfg.embed.get("sim_high", 0.72))
    req_vecs = enc.encode([r["text"] for r in reqs], query=True) if enc else None
    texts = [entry_text(e) for e, *_ in blocks]
    block_vecs = enc.encode(texts) if enc and texts else None

    skill_sets = []
    for bi, (e, sec, on, _k) in enumerate(blocks):
        sk = set(taxonomy.find_in_text(texts[bi]))
        pp = _find_profile_project(entry_label(e), by_slug) if on else None
        if e.get("source"):
            pp = next((p for p in prof.get("projects", []) if p["key"] == e["source"]["key"]), None)
        if pp:
            sk |= {taxonomy.canonical(x) or x for x in pp.get("skills", [])}
        skill_sets.append(sk)
    # A skill most of the person's projects share (Node, React) says little about which one to show:
    # weight each by how rare it is across the candidates.
    df = {s: sum(s in sk for sk in skill_sets) / max(1, len(skill_sets)) for s in jd_sk}

    scored = []
    for bi, (e, sec, on, _k) in enumerate(blocks):
        text, sk = texts[bi], skill_sets[bi]
        hit = {s: jd_sk[s] * GENERIC.get(s, 1.0) * (1.0 + (1.0 - df[s])) for s in sk if s in jd_sk}
        skill_fit = sum(w * (0.5 + 0.5 * strength.get(s, 0.4)) for s, w in hit.items()) / sk_total
        skill_fit = min(1.0, skill_fit * 2.2)
        sem, best_req = 0.0, ""
        if req_vecs is not None and block_vecs is not None:
            sims = req_vecs @ block_vecs[bi]
            w = [r["weight"] for r in reqs]
            order = sorted(range(len(reqs)), key=lambda i: -sims[i] * w[i])[:3]
            sem = sum(_cal(float(sims[i]), lo, hi) * w[i] for i in order) / (sum(w[i] for i in order) or 1)
            best_req = reqs[order[0]]["text"] if order else ""
        score = 0.55 * skill_fit + 0.45 * sem if enc else skill_fit
        # bullets: relevance to the posting, for ordering and trimming
        bl = []
        for it in e["items"]:
            if it["type"] != "bullet":
                continue
            bt = _plain(it["text"], it.get("raw", False))
            bsk = set(taxonomy.find_in_text(bt))
            bs = sum(w for s, w in jd_sk.items() if s in bsk) / sk_total
            bsem = 0.0
            if enc is not None:
                v = enc.encode([bt])[0]
                bsem = _cal(float((req_vecs @ v).max()), lo, hi)
            bl.append({"id": it["id"], "score": round(min(1.0, 0.5 * min(1.0, bs * 3) + 0.5 * bsem if enc else bs * 3), 3),
                       "skills": sorted(s for s in bsk if s in jd_sk)})
        scored.append({"id": e["id"], "label": entry_label(e), "section": sec, "on_resume": on,
                       "score": round(score, 3), "skill_fit": round(skill_fit, 3), "semantic": round(sem, 3),
                       "matched": sorted(hit, key=lambda s: -hit[s]), "best_requirement": best_req,
                       "bullets": bl, "draft": bool(e.get("source")),
                       "source": e.get("source")})
    scored.sort(key=lambda x: -x["score"])

    gaps = skill_gaps(cfg, jd_sk, doc, strength, defendable, never, prof)
    return {"requirements": [{"text": r["text"], "section": r["section"], "skills": r["skills"]} for r in reqs],
            "jd_skills": jd_sk, "blocks": scored, "gaps": gaps, "semantic": enc is not None,
            "coverage": coverage(jd_sk, doc)}


def skill_gaps(cfg, jd_sk, doc, strength, defendable, never, prof) -> list[dict]:
    """Every JD skill with how far the person can back it: addable (defendable / strong evidence), thin, unproven, or blocked."""
    ev = {s["name"]: s.get("evidence", [])[:3] for s in prof.get("skills", [])}
    out = []
    for s, w in sorted(jd_sk.items(), key=lambda x: -x[1]):
        if s in never:
            state = "blocked"
        elif s in defendable or strength.get(s, 0) >= 0.5:
            state = "addable"
        elif strength.get(s, 0) >= 0.15:
            state = "thin"
        else:
            state = "unproven"
        out.append({"skill": s, "weight": w, "state": state, "evidence": ev.get(s, [])})
    return out


def coverage(jd_sk: dict[str, float], doc: dict) -> dict:
    have = set(taxonomy.find_in_text(doc_text(doc)))
    total = sum(jd_sk.values()) or 1.0
    got = sum(w for s, w in jd_sk.items() if s in have)
    return {"pct": round(100 * got / total), "covered": sorted(s for s in jd_sk if s in have),
            "missing": sorted(s for s in jd_sk if s not in have)}


# ---- auto-tailor --------------------------------------------------------------------------------

def auto_tailor(doc: dict, bench: list[dict], analysis: dict, max_projects: int = 3) -> dict:
    """Return {"doc", "bench", "changes"}: best projects first (swap in bench ones if they beat the resume's),
    bullets ordered by relevance within their group, skills led by what the posting asks for."""
    by_id = {b["id"]: b for b in analysis["blocks"]}
    jd_sk = analysis["jd_skills"]
    doc = json.loads(json.dumps(doc))
    bench = json.loads(json.dumps(bench))
    changes: list[str] = []
    proj = next((s for s in doc["sections"] if s["title"].lower().startswith("project")), None)
    if proj:
        pool = [e for e in proj["items"] if e["type"] == "entry"] + [e for e in bench if not e.get("stash")]
        pool.sort(key=lambda e: -by_id.get(e["id"], {}).get("score", 0))
        keep = pool[:max_projects]
        keep_ids = {e["id"] for e in keep}
        before = [entry_label(e) for e in proj["items"] if e["type"] == "entry"]
        out_bench = [e for e in pool if e["id"] not in keep_ids] + [e for e in bench if e.get("stash")]
        proj["items"] = keep
        bench = out_bench
        after = [entry_label(e) for e in keep]
        if before != after:
            changes.append("Projects: " + " > ".join(after))
    for s in doc["sections"]:
        for e in s["items"]:
            if e["type"] != "entry" or e["id"] not in by_id:
                continue
            rel = {b["id"]: b["score"] for b in by_id[e["id"]]["bullets"]}
            groups: list[list[dict]] = [[]]
            for it in e["items"]:
                if it["type"] == "group":
                    groups.append([it])
                else:
                    groups[-1].append(it)
            new = []
            for g in groups:
                head = [x for x in g if x["type"] == "group"]
                bl = [x for x in g if x["type"] == "bullet"]
                pin = bl[:1] if e["cmd"] == "proj" else []   # a project's first bullet says what it is
                bl = pin + sorted(bl[len(pin):], key=lambda x: -rel.get(x["id"], 0))
                new += head + bl
            if [i["id"] for i in new] != [i["id"] for i in e["items"]]:
                changes.append(f"Reordered bullets in {entry_label(e)}")
            e["items"] = new
        if s["kind"] == "skills":
            for it in s["items"]:
                if it["type"] == "skillline":
                    key = lambda c: -jd_sk.get(taxonomy.canonical(c) or c, 0)   # noqa: E731
                    new = sorted(it["chips"], key=key)
                    if new != it["chips"]:
                        changes.append(f"Skills: led {it['cat']} with what the posting asks for")
                    it["chips"] = new
            s["items"].sort(key=lambda it: -max([jd_sk.get(taxonomy.canonical(c) or c, 0) for c in it.get("chips", [])] or [0]))
    return {"doc": doc, "bench": bench, "changes": changes}


# ---- build ---------------------------------------------------------------------------------------

def _paths(sid: str) -> tuple[Path, Path, Path]:
    sid = re.sub(r"[^A-Za-z0-9_-]", "", sid) or "draft"
    return STUDIO / f"{sid}.tex", STUDIO / f"{sid}.pdf", STUDIO / f"{sid}.json"


def build(doc: dict, sid: str = "draft") -> dict:
    """Render and compile. Returns {ok, pages, error, tex, pdf (path)}; one Tectonic run at a time."""
    tex_p, pdf_p, _ = _paths(sid)
    STUDIO.mkdir(parents=True, exist_ok=True)
    tex = render(doc)
    tex_p.write_text(tex, encoding="utf-8")
    with _LOCK:
        res = resumemod.compile_tex(tex_p)
    return {"ok": res["ok"], "pages": res["pages"], "error": res["error"], "tex": tex,
            "pdf": str(pdf_p) if res["pdf"] else None, "v": int(time.time() * 1000)}


def fit_one_page(doc: dict, bench: list[dict], analysis: dict | None, sid: str = "draft",
                 max_projects: int = 3, max_rounds: int = 12) -> dict:
    """Trim until the resume is one page, least relevant first: projects beyond `max_projects` go to the bench, then
    single bullets (an entry always keeps one), then the weakest remaining project. Education and Experience are untouched."""
    doc = json.loads(json.dumps(doc))
    bench = json.loads(json.dumps(bench))
    blocks = (analysis or {}).get("blocks", [])
    rel = {b["id"]: b["score"] for blk in blocks for b in blk["bullets"]}
    escore = {blk["id"]: blk["score"] for blk in blocks}
    removed: list[dict] = []
    res = build(doc, sid)

    def projects():
        sec = next((s for s in doc["sections"] if s["title"].lower().startswith("project")), None)
        return sec, [e for e in (sec["items"] if sec else []) if e["type"] == "entry"]

    def weakest_project(ents):   # unscored entries rank by position: later is weaker
        return min(enumerate(ents), key=lambda ie: (escore.get(ie[1]["id"], 0.5 - ie[0] * 0.01)))[1]

    def to_bench(sec, e):
        sec["items"].remove(e)
        bench.append(e)
        removed.append({"entry": entry_label(e), "text": "whole project"})

    for _ in range(max_rounds):
        if not res["pages"] or (res["pages"] <= 1 and res["ok"]):
            break
        sec, ents = projects()
        if sec and len(ents) > max_projects:
            to_bench(sec, weakest_project(ents))
        else:
            cands = [(rel.get(b["id"], 0.5), e, b) for s in doc["sections"]
                     if s["kind"] == "entries" and s["title"].lower() not in ("education", "experience")
                     for e in s["items"] if e["type"] == "entry"
                     for bl in [[i for i in e["items"] if i["type"] == "bullet"]] if len(bl) > 1 for b in bl]
            if cands:
                _, e, b = min(cands, key=lambda c: c[0])
                e["items"].remove(b)
                removed.append({"entry": entry_label(e), "text": _plain(b["text"], b.get("raw", False))[:90]})
                bench.append({"id": _id("e"), "type": "entry", "cmd": "proj", "raw": False,
                              "name": f"Removed bullet: {entry_label(e)}", "stack": "", "tail": "", "items": [b], "stash": True})
            elif sec and len(ents) > 1:
                to_bench(sec, weakest_project(ents))
            else:
                break
        res = build(doc, sid)
    return {"doc": doc, "bench": bench, "removed": removed, "build": res}


def save_draft(sid: str, payload: dict) -> str:
    sid = re.sub(r"[^A-Za-z0-9_-]", "", sid) or uuid.uuid4().hex[:8]
    STUDIO.mkdir(parents=True, exist_ok=True)
    payload = {**payload, "saved": time.strftime("%Y-%m-%d %H:%M")}
    write_json(STUDIO / f"{sid}.json", payload)
    return sid


def list_drafts() -> list[dict]:
    out = []
    for p in sorted(STUDIO.glob("*.json"), key=lambda p: -p.stat().st_mtime) if STUDIO.exists() else []:
        d = read_json(p, {}) or {}
        out.append({"id": p.stem, "company": d.get("company", ""), "title": d.get("title", ""), "saved": d.get("saved", "")})
    return out


def load_draft(sid: str) -> dict:
    _, _, jp = _paths(sid)
    d = read_json(jp)
    if not d:
        raise FileNotFoundError(sid)
    return d


def library_copy(sid: str, company: str, title: str) -> Path:
    """Copy the built PDF/TeX into me/resumes/<company>-<role> (the shared resume library)."""
    tex_p, pdf_p, _ = _paths(sid)
    base = f"{slug(company, 30)}-{slug(title, 40)}".strip("-") or sid
    P.resumes.mkdir(parents=True, exist_ok=True)
    (P.resumes / f"{base}.tex").write_text(tex_p.read_text(encoding="utf-8"), encoding="utf-8")
    if pdf_p.exists():
        (P.resumes / f"{base}.pdf").write_bytes(pdf_p.read_bytes())
    return P.resumes / f"{base}.pdf"


def download_name(first_name: str, title: str, ext: str = "pdf") -> str:
    """'Sudhanshu <role>.pdf' (project convention for uploaded resumes)."""
    role = re.sub(r"[^A-Za-z0-9 &+.-]+", " ", title).strip()
    role = re.sub(r"\s+", " ", role)[:60].strip()
    return f"{first_name} {role}.{ext}".replace("  ", " ") if role else f"{first_name} Resume.{ext}"
