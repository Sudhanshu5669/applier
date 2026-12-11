"""Resume Studio backend: inspect, edit, verify, diff, ATS-check, and compile resumes in me/resumes/.

Reads applier's base resume and archive read-only; writes only inside Applier-2's me/resumes/,
me/briefs/, me/jobs_extra.json, and data/cache/jd/.
"""

from __future__ import annotations

import datetime as dt
import difflib
import hashlib
import json
import re
import shutil
import time
from pathlib import Path
from typing import Any

from . import brief as briefmod
from . import jobs as jobsmod
from . import resume as resumemod
from . import taxonomy
from .config import ME, P, Config
from .crawl import resume as rparse
from .util import read_json, safe_name, slug, truncate, write_json

META_FILE = P.resumes / "_meta.json"
NEW_LINE_RE = re.compile(r"^([ \t]*)%\s*NEW\b(.*)$", re.IGNORECASE)
URL_RE = re.compile(r"https?://[^\s)>\]\"']+")
SKILL_CAT_RE = re.compile(r"^(\\textbf\{[^}]+\}\s*)(.*)$", re.DOTALL)

VALID_STATUSES = ("draft", "verified", "ready", "applied", "interview", "archived")


def _meta_all() -> dict[str, dict]:
    data = read_json(META_FILE, {})
    return data if isinstance(data, dict) else {}


def _save_meta_all(meta: dict[str, dict]) -> None:
    P.resumes.mkdir(parents=True, exist_ok=True)
    write_json(META_FILE, meta)


def _jobs_index() -> tuple[list[dict], dict[str, dict], dict[str, dict]]:
    ranked = read_json(P.matches / "ranked.json", []) or []
    jobs = read_json(P.matches / "jobs.json", []) or []
    by_id = {j["id"]: j for j in jobs}
    ranked_by_id = {r["id"]: r for r in ranked}
    # Merge ranked order first, then any job not yet in ranked
    ordered = []
    seen = set()
    for r in ranked:
        j = by_id.get(r["id"], {})
        ordered.append({**j, **r})
        seen.add(r["id"])
    for j in jobs:
        if j["id"] not in seen:
            ordered.append({**j, "score": None, "coverage": 0, "skill_fit": 0, "top_project": "", "missing": []})
    return ordered, by_id, ranked_by_id


def _infer_job_id(filename: str, ordered_jobs: list[dict]) -> str:
    stem = Path(filename).stem.lower()
    if stem.startswith("sudhanshu-") or stem.startswith("sudanshu"):
        return ""
    best_id, best_len = "", 0
    for j in ordered_jobs:
        expected = f"{slug(j.get('company', ''), 30)}-{slug(j.get('title', ''), 40)}"
        co = slug(j.get("company", ""), 30)
        if stem == expected:
            return j["id"]
        if co and len(co) >= 3 and stem.startswith(co + "-") and len(co) > best_len:
            best_id, best_len = j["id"], len(co)
    return best_id


def _resolve_local(name: str, allowed_exts: tuple[str, ...] = (".tex", ".pdf")) -> Path:
    if not name or "/" in name or "\\" in name or ".." in name or name.startswith("_"):
        raise ValueError("invalid resume filename")
    p = (P.resumes / name).resolve()
    root = P.resumes.resolve()
    if p.parent != root or p.suffix.lower() not in allowed_exts:
        raise ValueError("invalid resume path")
    return p


def _resolve_applier(cfg: Config, rel: str) -> Path:
    if not rel or ".." in rel:
        raise ValueError("invalid archive path")
    me_root = (cfg.applier_root / "me").resolve()
    p = (me_root / rel).resolve()
    if me_root not in p.parents and p != me_root:
        raise ValueError("path outside applier/me")
    if p.suffix.lower() not in (".tex", ".pdf"):
        raise ValueError("invalid file type")
    if not p.exists():
        raise FileNotFoundError(rel)
    return p


def base_sync_status(cfg: Config) -> dict:
    """Read-only check mirroring applier's scripts/build_resume.py --check."""
    base_tex = cfg.base_resume
    base_pdf = base_tex.with_suffix(".pdf")
    stamp = cfg.applier_root / "me" / ".resume.pdf.sha256"
    if not base_tex.exists():
        return {"exists": False, "synced": False, "warning": "Base resume.tex not found in applier"}
    if not base_pdf.exists():
        return {"exists": True, "synced": True, "pages": 0, "warning": "Base resume.pdf not compiled yet"}
    pdf_sha = hashlib.sha256(base_pdf.read_bytes()).hexdigest()
    stamp_sha = stamp.read_text(encoding="utf-8").strip() if stamp.exists() else ""
    synced = bool(stamp_sha and stamp_sha == pdf_sha)
    warning = "" if synced else "applier/me/resume.pdf was replaced by hand after resume.tex was last built."
    return {
        "exists": True,
        "synced": synced,
        "pages": resumemod.pages(base_pdf),
        "tex_mtime": base_tex.stat().st_mtime,
        "pdf_mtime": base_pdf.stat().st_mtime,
        "warning": warning,
    }


def find_unverified(tex: str) -> list[dict]:
    """Find % NEW ... - verify comment lines and attach the following line/bullet."""
    lines = tex.splitlines()
    out = []
    for idx, line in enumerate(lines):
        m = NEW_LINE_RE.match(line)
        if not m:
            continue
        note = m.group(2).strip(" -:")
        urls = URL_RE.findall(line)
        preview = ""
        target_line = None
        for j in range(idx + 1, min(idx + 5, len(lines))):
            nxt = lines[j].strip()
            if nxt and not nxt.startswith("%"):
                preview = rparse.detex(nxt)
                target_line = j + 1
                break
        out.append({
            "line": idx + 1,
            "target_line": target_line,
            "comment": line.strip(),
            "note": note,
            "url": urls[0] if urls else "",
            "preview": preview,
        })
    return out


def _split_top_level(text: str, sep: str = ",") -> list[str]:
    """Split on sep outside () and {} so 'SQL (PostgreSQL, MySQL)' stays intact."""
    parts, buf = [], []
    dp = db = 0
    for ch in text:
        if ch == "(":
            dp += 1
        elif ch == ")" and dp > 0:
            dp -= 1
        elif ch == "{":
            db += 1
        elif ch == "}" and db > 0:
            db -= 1
        if ch == sep and dp == 0 and db == 0:
            item = "".join(buf).strip()
            if item:
                parts.append(item)
            buf = []
        else:
            buf.append(ch)
    tail = "".join(buf).strip()
    if tail:
        parts.append(tail)
    return parts


def parse_structured(tex: str) -> dict:
    """Parse Jake's resume .tex into sections, entries, bullets with exact spans for safe editing."""
    doc_idx = tex.find("\\begin{document}")
    body_start = doc_idx + len("\\begin{document}") if doc_idx >= 0 else 0
    end_idx = tex.rfind("\\end{document}")
    body_end = end_idx if end_idx > body_start else len(tex)

    token_re = re.compile(r"\\(section|resumeSubheading|resumeProjectHeading|resumeItem|resumeGroupLabel)\b")
    sections: list[dict] = []
    cur_sec: dict | None = None
    cur_entry: dict | None = None
    cur_group = ""
    i = body_start

    def _preceding_new_start(pos: int) -> int:
        """Include immediately preceding % NEW comment line if present."""
        line_start = tex.rfind("\n", 0, pos)
        line_start = 0 if line_start < 0 else line_start + 1
        prev_end = line_start - 1
        if prev_end <= 0:
            return line_start
        prev_start = tex.rfind("\n", 0, prev_end)
        prev_start = 0 if prev_start < 0 else prev_start + 1
        prev_line = tex[prev_start:prev_end]
        if NEW_LINE_RE.match(prev_line):
            return prev_start
        return line_start

    def _line_end(pos: int) -> int:
        nl = tex.find("\n", pos)
        return nl + 1 if nl >= 0 else len(tex)

    while i < body_end:
        m = token_re.search(tex, i, body_end)
        if not m:
            break
        cmd = m.group(1)
        if cmd == "section":
            args, nxt = rparse._args(tex, m.end(), 1)
            title = rparse.detex(args[0]) if args else ""
            cur_sec = {"title": title, "kind": title.lower(), "entries": [], "bullets": []}
            sections.append(cur_sec)
            cur_entry = None
            cur_group = ""
            i = nxt
        elif cmd in ("resumeSubheading", "resumeProjectHeading"):
            nargs = 4 if cmd == "resumeSubheading" else 2
            args, nxt = rparse._args(tex, m.end(), nargs)
            if cur_sec is None:
                cur_sec = {"title": "Body", "kind": "body", "entries": [], "bullets": []}
                sections.append(cur_sec)
            block_start = _preceding_new_start(m.start())
            # Find matching \resumeItemListEnd if bullets follow before next heading/section
            cur_entry = {
                "id": f"e{len(sections)}_{len(cur_sec['entries'])}",
                "cmd": cmd,
                "head": [rparse.detex(a) for a in args],
                "head_raw": args,
                "start": m.start(),
                "block_start": block_start,
                "head_end": _line_end(nxt),
                "bullets": [],
                "has_new": block_start < tex.rfind("\n", 0, m.start()) + 1,
            }
            cur_sec["entries"].append(cur_entry)
            cur_group = ""
            i = nxt
        elif cmd == "resumeGroupLabel":
            args, nxt = rparse._args(tex, m.end(), 1)
            cur_group = rparse.detex(args[0]) if args else ""
            i = nxt
        else:  # resumeItem
            args, nxt = rparse._args(tex, m.end(), 1)
            raw = args[0] if args else ""
            text = rparse.detex(raw)
            if cur_sec is None:
                cur_sec = {"title": "Body", "kind": "body", "entries": [], "bullets": []}
                sections.append(cur_sec)
            b_start = _preceding_new_start(m.start())
            b_line_start = tex.rfind("\n", 0, m.start()) + 1
            b_end = _line_end(nxt)
            # Determine inner argument span for direct text replacement
            arg_open = tex.find("{", m.end())
            arg_close = nxt - 1
            skills_cat = None
            skills_items = None
            if "skill" in cur_sec["kind"]:
                sm = SKILL_CAT_RE.match(raw.strip())
                if sm:
                    skills_cat = rparse.detex(sm.group(1)).rstrip(":").strip()
                    skills_items = _split_top_level(sm.group(2))
            item = {
                "id": f"b{len(sections)}_{len(cur_entry['bullets']) if cur_entry else len(cur_sec['bullets'])}",
                "group": cur_group,
                "text": text,
                "raw": raw,
                "start": m.start(),
                "block_start": b_start,
                "end": b_end,
                "arg_start": arg_open + 1,
                "arg_end": arg_close,
                "has_new": b_start < b_line_start,
                "skills_cat": skills_cat,
                "skills_items": skills_items,
                "skills": sorted(taxonomy.find_in_text(text)),
            }
            if cur_entry is not None:
                cur_entry["bullets"].append(item)
            else:
                cur_sec["bullets"].append(item)
            i = nxt

    # Compute full block_end for entries (to \resumeItemListEnd or last bullet)
    for sec in sections:
        for idx, ent in enumerate(sec["entries"]):
            if ent["bullets"]:
                tail = ent["bullets"][-1]["end"]
                list_end = tex.find("\\resumeItemListEnd", tail)
                next_start = sec["entries"][idx + 1]["block_start"] if idx + 1 < len(sec["entries"]) else body_end
                if 0 <= list_end < next_start:
                    ent["block_end"] = _line_end(list_end + len("\\resumeItemListEnd"))
                else:
                    ent["block_end"] = tail
            else:
                ent["block_end"] = ent["head_end"]

    return {
        "sections": sections,
        "unverified": find_unverified(tex),
        "skills": sorted({sk for sec in sections for b in sec["bullets"] for sk in b["skills"]}
                         | {sk for sec in sections for e in sec["entries"] for b in e["bullets"] for sk in b["skills"]}),
    }


def _resume_summary(path: Path, ordered_jobs: list[dict], meta: dict[str, dict]) -> dict:
    name = path.name
    stem = path.stem
    m = meta.get(name) or meta.get(stem) or {}
    is_tex = path.suffix.lower() == ".tex"
    tex_path = path if is_tex else path.with_suffix(".tex")
    pdf_path = path.with_suffix(".pdf") if is_tex else path

    tex_exists = tex_path.exists()
    pdf_exists = pdf_path.exists()
    tex_mtime = tex_path.stat().st_mtime if tex_exists else 0.0
    pdf_mtime = pdf_path.stat().st_mtime if pdf_exists else 0.0
    pages = resumemod.pages(pdf_path) if pdf_exists else 0

    unverified_count = 0
    if tex_exists:
        unverified_count = len(find_unverified(tex_path.read_text(encoding="utf-8")))

    job_id = m.get("job_id") or _infer_job_id(name, ordered_jobs)
    job = next((j for j in ordered_jobs if j["id"] == job_id), None)

    if not is_tex:
        build_state = "pdf_only"
    elif not pdf_exists:
        build_state = "unbuilt"
    elif tex_mtime > pdf_mtime + 1.0:
        build_state = "stale"
    elif pages == 1:
        build_state = "ok"
    else:
        build_state = "overflow"

    return {
        "name": name,
        "stem": stem,
        "kind": "tex" if is_tex else "pdf",
        "has_tex": tex_exists,
        "has_pdf": pdf_exists,
        "pdf_name": pdf_path.name if pdf_exists else "",
        "pages": pages,
        "build_state": build_state,
        "unverified": unverified_count,
        "mtime": max(tex_mtime, pdf_mtime),
        "pdf_size": pdf_path.stat().st_size if pdf_exists else 0,
        "job_id": job_id,
        "job": {
            "id": job["id"],
            "company": job["company"],
            "title": job["title"],
            "score": job.get("score"),
            "closed": bool(job.get("page_says_closed")),
            "url": job.get("url", ""),
        } if job else None,
        "status": m.get("status", "draft"),
        "applied_at": m.get("applied_at", ""),
        "export_name": m.get("export_name", ""),
        "notes": m.get("notes", ""),
        "archived": bool(m.get("archived", False)),
    }


def list_all(cfg: Config) -> dict:
    P.resumes.mkdir(parents=True, exist_ok=True)
    ordered_jobs, _, _ = _jobs_index()
    meta = _meta_all()

    # Collect .tex files plus standalone .pdf files that don't have a matching .tex
    files = sorted(P.resumes.iterdir(), key=lambda p: p.stat().st_mtime, reverse=True)
    tex_stems = {p.stem for p in files if p.is_file() and p.suffix.lower() == ".tex"}
    items = []
    for p in files:
        if not p.is_file() or p.name.startswith("_"):
            continue
        suf = p.suffix.lower()
        if suf == ".tex" or (suf == ".pdf" and p.stem not in tex_stems):
            items.append(_resume_summary(p, ordered_jobs, meta))

    # Read-only applier archive list
    archive = []
    app_me = cfg.applier_root / "me"
    if (app_me / "resumes").exists():
        arch_files = sorted((app_me / "resumes").iterdir(), key=lambda p: p.stat().st_mtime, reverse=True)
        arch_tex = {p.stem for p in arch_files if p.is_file() and p.suffix.lower() == ".tex"}
        for p in arch_files:
            if p.is_file() and (p.suffix.lower() == ".tex" or (p.suffix.lower() == ".pdf" and p.stem not in arch_tex)):
                pdf = p.with_suffix(".pdf") if p.suffix.lower() == ".tex" else p
                archive.append({
                    "name": p.name,
                    "rel": f"resumes/{p.name}",
                    "kind": "tex" if p.suffix.lower() == ".tex" else "pdf",
                    "has_pdf": pdf.exists(),
                    "pdf_rel": f"resumes/{pdf.name}" if pdf.exists() else "",
                    "mtime": p.stat().st_mtime,
                })
    general_pdfs = []
    if app_me.exists():
        for p in sorted(app_me.glob("*.pdf")):
            if p.name.startswith("resume"):
                continue
            general_pdfs.append({"name": p.name, "rel": p.name, "mtime": p.stat().st_mtime})

    # Jobs list (lightweight for picker)
    jobs_light = [{
        "id": j["id"],
        "company": j.get("company", ""),
        "title": j.get("title", ""),
        "score": j.get("score"),
        "type": j.get("type", ""),
        "location": j.get("location", ""),
        "url": j.get("url", ""),
        "has_jd": bool(j.get("has_jd") or j.get("requirements")),
        "closed": bool(j.get("page_says_closed")),
    } for j in ordered_jobs]

    return {
        "resumes": items,
        "base": base_sync_status(cfg),
        "archive": archive,
        "general_pdfs": general_pdfs,
        "jobs": jobs_light,
        "defendable_skills": cfg.defendable_skills,
        "never_claim": cfg.never_claim,
    }


def extract_pdf_text(pdf_path: Path) -> str:
    if not pdf_path.exists():
        return ""
    try:
        import logging
        import pypdf
        logging.getLogger("pypdf").setLevel(logging.ERROR)
        reader = pypdf.PdfReader(str(pdf_path))
        return "\n\n".join((page.extract_text() or "").strip() for page in reader.pages).strip()
    except Exception as e:
        return f"(could not extract PDF text: {e})"


def get_resume(cfg: Config, name: str, source: str = "local") -> dict:
    ordered_jobs, _, _ = _jobs_index()
    meta = _meta_all()
    if source == "base":
        tex_path = cfg.base_resume
        pdf_path = tex_path.with_suffix(".pdf")
        tex = tex_path.read_text(encoding="utf-8") if tex_path.exists() else ""
        return {
            "source": "base",
            "readonly": True,
            "name": "resume.tex",
            "rel": "resume.tex",
            "tex": tex,
            "structured": parse_structured(tex) if tex else {"sections": [], "unverified": [], "skills": []},
            "pdf_url": "/api/resumes/pdf?source=base&rel=resume.pdf" if pdf_path.exists() else "",
            "pdf_text": extract_pdf_text(pdf_path),
            "pages": resumemod.pages(pdf_path) if pdf_path.exists() else 0,
            "base": base_sync_status(cfg),
        }
    if source == "archive":
        p = _resolve_applier(cfg, name)
        is_tex = p.suffix.lower() == ".tex"
        pdf_path = p.with_suffix(".pdf") if is_tex else p
        pdf_rel = str(pdf_path.relative_to((cfg.applier_root / "me").resolve())).replace("\\", "/")
        tex = p.read_text(encoding="utf-8") if is_tex else ""
        return {
            "source": "archive",
            "readonly": True,
            "name": p.name,
            "rel": name,
            "tex": tex,
            "structured": parse_structured(tex) if tex else {"sections": [], "unverified": [], "skills": []},
            "pdf_url": f"/api/resumes/pdf?source=archive&rel={pdf_rel}" if pdf_path.exists() else "",
            "pdf_text": extract_pdf_text(pdf_path),
            "pages": resumemod.pages(pdf_path) if pdf_path.exists() else 0,
        }

    p = _resolve_local(name)
    if not p.exists():
        raise FileNotFoundError(name)
    summary = _resume_summary(p, ordered_jobs, meta)
    tex = p.read_text(encoding="utf-8") if summary["has_tex"] else ""
    pdf_path = P.resumes / summary["pdf_name"] if summary["has_pdf"] else None
    brief_text = ""
    if summary.get("job"):
        bp = P.briefs / f"{slug(summary['job']['company'], 30)}-{slug(summary['job']['title'], 40)}.md"
        if bp.exists():
            brief_text = bp.read_text(encoding="utf-8")

    return {
        "source": "local",
        "readonly": False,
        **summary,
        "tex": tex,
        "structured": parse_structured(tex) if tex else {"sections": [], "unverified": [], "skills": []},
        "pdf_url": f"/api/resumes/pdf?source=local&name={summary['pdf_name']}" if summary["has_pdf"] else "",
        "pdf_text": extract_pdf_text(pdf_path) if pdf_path else "",
        "brief": brief_text,
    }


def _reorder_skills_in_tex(tex: str, lead_skills: list[str]) -> str:
    """Reorder skills inside \\section{Skills} \\resumeItem lines so lead_skills come first."""
    parsed = parse_structured(tex)
    lead_canon = [taxonomy.canonical(s) or s for s in lead_skills]
    rank = {s: i for i, s in enumerate(lead_canon)}
    replacements = []
    for sec in parsed["sections"]:
        if "skill" not in sec["kind"]:
            continue
        for b in sec["bullets"]:
            sm = SKILL_CAT_RE.match(b["raw"].strip())
            if not sm:
                continue
            prefix, rest = sm.group(1), sm.group(2)
            items = _split_top_level(rest)
            if len(items) < 2:
                continue
            indexed = []
            for pos, item in enumerate(items):
                c = taxonomy.canonical(item)
                r = rank.get(c, 9999) if c else 9999
                indexed.append((r, pos, item))
            indexed.sort(key=lambda x: (x[0], x[1]))
            new_raw = f"{prefix}{', '.join(x[2] for x in indexed)}"
            replacements.append((b["arg_start"], b["arg_end"], new_raw))
    for start, end, val in sorted(replacements, reverse=True):
        tex = tex[:start] + val + tex[end:]
    return tex


def _reorder_bullets_in_tex(tex: str, bullet_order: list[dict]) -> str:
    """Reorder bullets inside each project / experience group using pack.resume.bullet_order."""
    if not bullet_order:
        return tex
    # Build score lookup by normalized bullet text
    rel_by_prefix = []
    for b in bullet_order:
        t = re.sub(r"\s+", " ", b.get("text", "")).strip().rstrip("…").lower()
        if t:
            rel_by_prefix.append((t, float(b.get("relevance", 0))))

    def _score_bullet(text: str) -> float:
        low = re.sub(r"\s+", " ", text).strip().lower()
        best = 0.0
        for pref, sc in rel_by_prefix:
            if low.startswith(pref[:60]) or pref[:60] in low:
                best = max(best, sc)
        return best

    parsed = parse_structured(tex)
    # Reorder within contiguous same-group slices of each entry
    edits = []
    for sec in parsed["sections"]:
        if "skill" in sec["kind"] or "education" in sec["kind"]:
            continue
        for ent in sec["entries"]:
            bullets = ent["bullets"]
            if len(bullets) < 2:
                continue
            # Split into contiguous runs sharing the same group label
            runs: list[list[dict]] = []
            for b in bullets:
                if not runs or runs[-1][0]["group"] != b["group"]:
                    runs.append([b])
                else:
                    runs[-1].append(b)
            for run in runs:
                if len(run) < 2:
                    continue
                chunks = [tex[b["block_start"]:b["end"]] for b in run]
                order = sorted(range(len(run)), key=lambda idx: (-_score_bullet(run[idx]["text"]), idx))
                if order != list(range(len(run))):
                    span_start = run[0]["block_start"]
                    span_end = run[-1]["end"]
                    edits.append((span_start, span_end, "".join(chunks[idx] for idx in order)))
    for start, end, val in sorted(edits, reverse=True):
        tex = tex[:start] + val + tex[end:]
    return tex


def create_resume(cfg: Config, *, name: str = "", job_id: str = "", from_source: str = "base",
                  from_name: str = "", apply_skill_order: bool = False,
                  apply_bullet_order: bool = False, compile_now: bool = True) -> dict:
    ordered_jobs, _, _ = _jobs_index()
    job = next((j for j in ordered_jobs if j["id"] == job_id), None) if job_id else None

    if from_source == "local" and from_name:
        src_path = _resolve_local(from_name, (".tex",))
        tex = src_path.read_text(encoding="utf-8")
    elif from_source == "archive" and from_name:
        src_path = _resolve_applier(cfg, from_name)
        if src_path.suffix.lower() != ".tex":
            raise ValueError("selected archive item has no .tex source")
        tex = src_path.read_text(encoding="utf-8")
    else:
        if not cfg.base_resume.exists():
            raise FileNotFoundError("base resume.tex not found in applier")
        tex = cfg.base_resume.read_text(encoding="utf-8")

    if not name:
        if job:
            name = f"{slug(job['company'], 30)}-{slug(job['title'], 40)}.tex"
        else:
            name = f"custom-{dt.date.today().isoformat()}.tex"
    if not name.lower().endswith(".tex"):
        name += ".tex"
    # Normalize filename safely
    safe_stem = slug(Path(name).stem, 80)
    filename = f"{safe_stem}.tex"
    dest = _resolve_local(filename, (".tex",))
    if dest.exists():
        raise ValueError(f"{filename} already exists; pick another name or open it directly")

    if job and (apply_skill_order or apply_bullet_order):
        pack = read_json(P.packs / f"{safe_name(job['id'])}.json", {}) or {}
        rz = pack.get("resume", {}) or {}
        if apply_skill_order and rz.get("lead_with_skills"):
            tex = _reorder_skills_in_tex(tex, rz["lead_with_skills"])
        if apply_bullet_order and rz.get("bullet_order"):
            tex = _reorder_bullets_in_tex(tex, rz["bullet_order"])

    P.resumes.mkdir(parents=True, exist_ok=True)
    dest.write_text(tex, encoding="utf-8")

    meta = _meta_all()
    meta[filename] = {
        "job_id": job["id"] if job else "",
        "status": "draft",
        "applied_at": "",
        "export_name": f"Sudhanshu-Bhartiya-{slug(job['title'], 40)}.pdf" if job else "",
        "notes": "",
        "archived": False,
    }
    _save_meta_all(meta)

    build_res = None
    t0 = time.perf_counter()
    if compile_now:
        build_res = resumemod.compile_tex(dest)
    dt_ms = round((time.perf_counter() - t0) * 1000)
    sb = _serialize_build(build_res)
    if sb is not None:
        sb["ms"] = dt_ms

    return {**get_resume(cfg, filename, "local"), "build": sb}


def _serialize_build(res: dict | None) -> dict | None:
    if not res:
        return None
    return {
        "ok": res["ok"],
        "pages": res["pages"],
        "pdf_name": res["pdf"].name if res.get("pdf") else "",
        "error": res.get("error", ""),
    }


def save_tex(cfg: Config, name: str, tex: str, compile_now: bool = False) -> dict:
    p = _resolve_local(name, (".tex",))
    if not tex.strip():
        raise ValueError("LaTeX content cannot be empty")
    p.write_text(tex.replace("\r\n", "\n"), encoding="utf-8")
    build_res = None
    t0 = time.perf_counter()
    if compile_now:
        build_res = resumemod.compile_tex(p)
    dt_ms = round((time.perf_counter() - t0) * 1000)
    data = get_resume(cfg, p.name, "local")
    if build_res is not None:
        sb = _serialize_build(build_res)
        sb["ms"] = dt_ms
        data["build"] = sb
    return data


def build_tex(cfg: Config, name: str) -> dict:
    p = _resolve_local(name, (".tex",))
    if not p.exists():
        raise FileNotFoundError(name)
    t0 = time.perf_counter()
    res = resumemod.compile_tex(p)
    dt_ms = round((time.perf_counter() - t0) * 1000)
    sb = _serialize_build(res)
    sb["ms"] = dt_ms
    return {**get_resume(cfg, p.name, "local"), "build": sb}


def update_meta(cfg: Config, name: str, patch: dict) -> dict:
    p = _resolve_local(name)
    if not p.exists():
        raise FileNotFoundError(name)
    meta = _meta_all()
    cur = dict(meta.get(p.name, {}))
    if "job_id" in patch:
        cur["job_id"] = str(patch["job_id"] or "").strip()
    if "status" in patch:
        st = str(patch["status"]).strip().lower()
        if st not in VALID_STATUSES:
            raise ValueError(f"invalid status: {st}")
        cur["status"] = st
        if st == "applied" and not cur.get("applied_at") and not patch.get("applied_at"):
            cur["applied_at"] = dt.date.today().isoformat()
    if "applied_at" in patch:
        cur["applied_at"] = str(patch["applied_at"] or "").strip()
    if "export_name" in patch:
        cur["export_name"] = str(patch["export_name"] or "").strip()
    if "notes" in patch:
        cur["notes"] = str(patch["notes"] or "")[:4000]
    if "archived" in patch:
        cur["archived"] = bool(patch["archived"])
    meta[p.name] = cur
    _save_meta_all(meta)
    return get_resume(cfg, p.name, "local")


def delete_resume(name: str, also_pdf: bool = True) -> None:
    p = _resolve_local(name)
    if not p.exists():
        raise FileNotFoundError(name)
    p.unlink()
    if also_pdf and p.suffix.lower() == ".tex":
        pdf = p.with_suffix(".pdf")
        if pdf.exists():
            pdf.unlink()
    meta = _meta_all()
    if p.name in meta:
        del meta[p.name]
        _save_meta_all(meta)


def mutate_tex(cfg: Config, name: str, op: str, params: dict) -> dict:
    """Apply a deterministic structured edit to a .tex file and return updated resume state."""
    p = _resolve_local(name, (".tex",))
    tex = p.read_text(encoding="utf-8")
    parsed = parse_structured(tex)

    if op == "confirm_new":
        line_no = int(params.get("line", 0))
        lines = tex.splitlines(keepends=True)
        if not (1 <= line_no <= len(lines)) or not NEW_LINE_RE.match(lines[line_no - 1]):
            raise ValueError(f"line {line_no} is not a % NEW marker")
        del lines[line_no - 1]
        tex = "".join(lines)
    elif op == "confirm_all_new":
        lines = tex.splitlines(keepends=True)
        tex = "".join(ln for ln in lines if not NEW_LINE_RE.match(ln))
    elif op == "remove_new_block":
        line_no = int(params.get("line", 0))
        lines = tex.splitlines(keepends=True)
        if not (1 <= line_no <= len(lines)) or not NEW_LINE_RE.match(lines[line_no - 1]):
            raise ValueError(f"line {line_no} is not a % NEW marker")
        # Find target line after comment
        del_end = line_no
        for j in range(line_no, min(line_no + 3, len(lines))):
            if lines[j].strip():
                del_end = j + 1
                break
        del lines[line_no - 1:del_end]
        tex = "".join(lines)
    elif op == "move_bullet":
        bid = str(params.get("bullet_id", ""))
        delta = int(params.get("delta", 0))
        found = None
        for sec in parsed["sections"]:
            for ent in sec["entries"]:
                for idx, b in enumerate(ent["bullets"]):
                    if b["id"] == bid:
                        found = (ent["bullets"], idx)
                        break
            for idx, b in enumerate(sec["bullets"]):
                if b["id"] == bid:
                    found = (sec["bullets"], idx)
                    break
        if not found:
            raise ValueError("bullet not found")
        lst, idx = found
        nxt = idx + delta
        if not (0 <= nxt < len(lst)):
            raise ValueError("cannot move bullet further")
        a, b = (lst[idx], lst[nxt]) if idx < nxt else (lst[nxt], lst[idx])
        if a["group"] != b["group"]:
            raise ValueError("cannot move bullet across group labels")
        ca = tex[a["block_start"]:a["end"]]
        cb = tex[b["block_start"]:b["end"]]
        # Swap adjacent or non-adjacent exact slices
        tex = tex[:a["block_start"]] + cb + tex[a["end"]:b["block_start"]] + ca + tex[b["end"]:]
    elif op == "update_bullet":
        bid = str(params.get("bullet_id", ""))
        raw = str(params.get("raw", "")).strip()
        if not raw:
            raise ValueError("bullet text cannot be empty")
        target = None
        for sec in parsed["sections"]:
            for ent in sec["entries"]:
                for b in ent["bullets"]:
                    if b["id"] == bid:
                        target = b
            for b in sec["bullets"]:
                if b["id"] == bid:
                    target = b
        if not target:
            raise ValueError("bullet not found")
        tex = tex[:target["arg_start"]] + raw + tex[target["arg_end"]:]
    elif op == "delete_bullet":
        bid = str(params.get("bullet_id", ""))
        target = None
        for sec in parsed["sections"]:
            for ent in sec["entries"]:
                for b in ent["bullets"]:
                    if b["id"] == bid:
                        target = b
            for b in sec["bullets"]:
                if b["id"] == bid:
                    target = b
        if not target:
            raise ValueError("bullet not found")
        tex = tex[:target["block_start"]] + tex[target["end"]:]
    elif op == "add_bullet":
        eid = str(params.get("entry_id", ""))
        raw = str(params.get("raw", "")).strip()
        mark_new = bool(params.get("mark_new", True))
        if not raw:
            raise ValueError("bullet text cannot be empty")
        ent = next((e for s in parsed["sections"] for e in s["entries"] if e["id"] == eid), None)
        if not ent:
            raise ValueError("entry not found")
        prefix = "    % NEW - verify\n" if mark_new else ""
        ins = f"{prefix}    \\resumeItem{{{raw}}}\n"
        if ent["bullets"]:
            pos = ent["bullets"][-1]["end"]
            tex = tex[:pos] + ins + tex[pos:]
        else:
            pos = ent["head_end"]
            tex = tex[:pos] + f"  \\resumeItemListStart\n{ins}  \\resumeItemListEnd\n" + tex[pos:]
    elif op == "move_entry":
        eid = str(params.get("entry_id", ""))
        delta = int(params.get("delta", 0))
        sec_entries = None
        idx = -1
        for sec in parsed["sections"]:
            for i, ent in enumerate(sec["entries"]):
                if ent["id"] == eid:
                    sec_entries, idx = sec["entries"], i
                    break
        if sec_entries is None:
            raise ValueError("entry not found")
        nxt = idx + delta
        if not (0 <= nxt < len(sec_entries)):
            raise ValueError("cannot move entry further")
        a, b = (sec_entries[idx], sec_entries[nxt]) if idx < nxt else (sec_entries[nxt], sec_entries[idx])
        ca = tex[a["block_start"]:a["block_end"]]
        cb = tex[b["block_start"]:b["block_end"]]
        # Preserve whitespace between blocks cleanly
        mid = tex[a["block_end"]:b["block_start"]]
        tex = tex[:a["block_start"]] + cb + mid + ca + tex[b["block_end"]:]
    elif op == "reorder_skills":
        job_id = str(params.get("job_id", ""))
        lead = params.get("lead")
        if not lead and job_id:
            pack = read_json(P.packs / f"{safe_name(job_id)}.json", {}) or {}
            lead = (pack.get("resume") or {}).get("lead_with_skills", [])
        if not lead:
            raise ValueError("no lead skills list provided")
        tex = _reorder_skills_in_tex(tex, list(lead))
    elif op == "reorder_bullets_pack":
        job_id = str(params.get("job_id", ""))
        pack = read_json(P.packs / f"{safe_name(job_id)}.json", {}) or {}
        bo = (pack.get("resume") or {}).get("bullet_order", [])
        if not bo:
            raise ValueError("no bullet_order in job pack")
        tex = _reorder_bullets_in_tex(tex, bo)
    elif op == "add_skill":
        skill = str(params.get("skill", "")).strip()
        cat_idx = int(params.get("cat_index", -1))
        if not skill:
            raise ValueError("skill is required")
        skill_bullets = [b for s in parsed["sections"] if "skill" in s["kind"] for b in s["bullets"] if b["skills_items"] is not None]
        if not skill_bullets:
            raise ValueError("no Skills lines found")
        if cat_idx < 0 or cat_idx >= len(skill_bullets):
            # Pick best category by taxonomy cat
            sk_obj = taxonomy.skills().get(skill)
            cat = sk_obj.cat if sk_obj else "tool"
            cat_idx = 0 if cat == "language" else (len(skill_bullets) - 1)
        b = skill_bullets[cat_idx]
        sm = SKILL_CAT_RE.match(b["raw"].strip())
        if not sm:
            raise ValueError("unrecognized skill line format")
        items = _split_top_level(sm.group(2))
        canon_new = taxonomy.canonical(skill) or skill
        if any((taxonomy.canonical(x) or x) == canon_new for x in items):
            raise ValueError(f"{skill} is already on that skill line")
        items.append(skill)
        new_raw = f"{sm.group(1)}{', '.join(items)}"
        tex = tex[:b["arg_start"]] + new_raw + tex[b["arg_end"]:]
    elif op == "move_skill_item":
        bid = str(params.get("bullet_id", ""))
        idx = int(params.get("index", 0))
        delta = int(params.get("delta", 0))
        b = next((b for s in parsed["sections"] if "skill" in s["kind"] for b in s["bullets"] if b["id"] == bid), None)
        if not b or not b["skills_items"]:
            raise ValueError("skill line not found")
        items = list(b["skills_items"])
        nxt = idx + delta
        if not (0 <= idx < len(items)) or not (0 <= nxt < len(items)):
            raise ValueError("cannot move skill further")
        items[idx], items[nxt] = items[nxt], items[idx]
        sm = SKILL_CAT_RE.match(b["raw"].strip())
        new_raw = f"{sm.group(1)}{', '.join(items)}"
        tex = tex[:b["arg_start"]] + new_raw + tex[b["arg_end"]:]
    elif op == "remove_skill_item":
        bid = str(params.get("bullet_id", ""))
        idx = int(params.get("index", 0))
        b = next((b for s in parsed["sections"] if "skill" in s["kind"] for b in s["bullets"] if b["id"] == bid), None)
        if not b or not b["skills_items"]:
            raise ValueError("skill line not found")
        items = list(b["skills_items"])
        if len(items) <= 1 or not (0 <= idx < len(items)):
            raise ValueError("cannot remove skill item")
        items.pop(idx)
        sm = SKILL_CAT_RE.match(b["raw"].strip())
        new_raw = f"{sm.group(1)}{', '.join(items)}"
        tex = tex[:b["arg_start"]] + new_raw + tex[b["arg_end"]:]
    elif op == "insert_project":
        title = str(params.get("title", "")).strip()
        stack = str(params.get("stack", "")).strip()
        url = str(params.get("url", "")).strip()
        homepage = str(params.get("homepage", "")).strip()
        bullets = [str(x).strip() for x in (params.get("bullets") or []) if str(x).strip()]
        if not title:
            raise ValueError("project title required")
        proj_sec = next((s for s in parsed["sections"] if "project" in s["kind"]), None)
        if not proj_sec:
            raise ValueError("Projects section not found")
        links = []
        if homepage:
            links.append(f"\\href{{{homepage}}}{{Live}}")
        if url:
            links.append(f"\\href{{{url}}}{{GitHub}}")
        right = f"{{\\small{' ~ '.join(links)}}}" if links else "{}"
        b_lines = "".join(f"    % NEW - verify\n    \\resumeItem{{{b}}}\n" for b in (bullets or ["TODO: describe what you built from repo evidence."]))
        block = (
            f"\n  % NEW from {url or title} - verify\n"
            f"  \\resumeProjectHeading{{\\textbf{{{title}}} | \\emph{{{stack}}}}}{right}\n"
            f"  \\resumeItemListStart\n{b_lines}  \\resumeItemListEnd\n"
        )
        pos = proj_sec["entries"][0]["block_start"] if proj_sec["entries"] else tex.find("\\end{document}")
        tex = tex[:pos] + block + tex[pos:]
    elif op == "delete_entry":
        eid = str(params.get("entry_id", ""))
        ent = next((e for s in parsed["sections"] for e in s["entries"] if e["id"] == eid), None)
        if not ent:
            raise ValueError("entry not found")
        tex = tex[:ent["block_start"]] + tex[ent["block_end"]:]
    else:
        raise ValueError(f"unknown op: {op}")

    p.write_text(tex, encoding="utf-8")
    return get_resume(cfg, p.name, "local")


def diff_resumes(cfg: Config, left_name: str, right_source: str = "base", right_name: str = "") -> dict:
    left_p = _resolve_local(left_name, (".tex",))
    left_tex = left_p.read_text(encoding="utf-8")
    if right_source == "base":
        right_label = "Base resume (applier/me/resume.tex)"
        right_tex = cfg.base_resume.read_text(encoding="utf-8") if cfg.base_resume.exists() else ""
    elif right_source == "archive":
        rp = _resolve_applier(cfg, right_name)
        right_label = f"applier/{right_name}"
        right_tex = rp.read_text(encoding="utf-8")
    else:
        rp = _resolve_local(right_name, (".tex",))
        right_label = right_name
        right_tex = rp.read_text(encoding="utf-8")

    udiff = list(difflib.unified_diff(
        right_tex.splitlines(), left_tex.splitlines(),
        fromfile=right_label, tofile=left_name, lineterm="", n=3
    ))

    lp = parse_structured(left_tex)
    rp = parse_structured(right_tex)
    l_projs = [e["head"][0].split("|")[0].strip() for s in lp["sections"] if "project" in s["kind"] for e in s["entries"] if e["head"]]
    r_projs = [e["head"][0].split("|")[0].strip() for s in rp["sections"] if "project" in s["kind"] for e in s["entries"] if e["head"]]
    l_skills = set(lp["skills"])
    r_skills = set(rp["skills"])

    l_bullets = [b["text"] for s in lp["sections"] if "skill" not in s["kind"] for e in s["entries"] for b in e["bullets"]]
    r_bullets = [b["text"] for s in rp["sections"] if "skill" not in s["kind"] for e in s["entries"] for b in e["bullets"]]

    return {
        "left": left_name,
        "right": right_label,
        "unified": "\n".join(udiff),
        "has_changes": bool(udiff),
        "summary": {
            "skills_added": sorted(l_skills - r_skills),
            "skills_removed": sorted(r_skills - l_skills),
            "projects_added": [x for x in l_projs if x not in r_projs],
            "projects_removed": [x for x in r_projs if x not in l_projs],
            "bullets_added": [x for x in l_bullets if x not in r_bullets],
            "bullets_removed": [x for x in r_bullets if x not in l_bullets],
        },
    }


def check_against_job(cfg: Config, name: str, job_id: str, source: str = "local") -> dict:
    """Compare this specific resume .tex against a job pack + profile evidence + ATS checks."""
    res = get_resume(cfg, name, source)
    tex = res.get("tex", "")
    parsed = res.get("structured") or {"sections": [], "skills": [], "unverified": []}

    skills_section_items: list[str] = []
    for sec in parsed["sections"]:
        if "skill" in sec["kind"]:
            for b in sec["bullets"]:
                for item in (b.get("skills_items") or []):
                    c = taxonomy.canonical(item) or item
                    skills_section_items.append(c)

    resume_skills = set(parsed["skills"]) | set(skills_section_items)
    never_hits = sorted(s for s in resume_skills if s in {taxonomy.canonical(x) or x for x in cfg.never_claim})

    # ATS extraction warnings on PDF text
    pdf_text = res.get("pdf_text", "")
    ats_warnings = []
    if re.search(r"EDUCATiON|EXPERiENCE|SKiLLS|PROJECTs", pdf_text):
        ats_warnings.append("Small-caps extraction artifact detected in PDF text.")
    if res.get("pages", 0) > 1:
        ats_warnings.append(f"PDF is {res['pages']} pages (must be 1 page).")
    unv_count = len(parsed.get("unverified", []))
    if unv_count:
        ats_warnings.append(f"{unv_count} bullet/project line(s) still marked % NEW - verify.")
    if never_hits:
        ats_warnings.append(f"Contains never_claim skill(s): {', '.join(never_hits)}")

    pack = read_json(P.packs / f"{safe_name(job_id)}.json", {}) or {} if job_id else {}
    if not pack:
        return {
            "job_id": job_id,
            "has_pack": False,
            "resume_skills": sorted(resume_skills),
            "skills_section_order": skills_section_items,
            "ats_warnings": ats_warnings,
            "pdf_text": pdf_text,
        }

    prof = read_json(P.profile / "profile.json", {}) or {}
    prof_projects = {p["key"]: p for p in prof.get("projects", [])}
    defendable = {taxonomy.canonical(s) or s for s in cfg.defendable_skills}

    sk_pack = pack.get("skills", {}) or {}
    jd_skills = sk_pack.get("matched", []) + sk_pack.get("thin_evidence", []) + sk_pack.get("missing", [])
    jd_covered, jd_addable, jd_missing = [], [], []
    for item in jd_skills:
        s = item["skill"]
        if s in resume_skills:
            jd_covered.append({**item, "in_resume": True})
        elif item.get("strength", 0) >= 0.15:
            jd_addable.append({**item, "in_resume": False, "defendable": s in defendable})
        else:
            jd_missing.append({**item, "in_resume": False})

    # Score how well the current .tex text covers each JD requirement lexically
    plain_resume = " ".join(
        b["text"] for sec in parsed["sections"] for b in sec["bullets"]
    ) + " " + " ".join(
        b["text"] for sec in parsed["sections"] for e in sec["entries"] for b in e["bullets"]
    )
    plain_low = plain_resume.lower()

    reqs_checked = []
    for r in pack.get("requirements", []):
        r_skills = r.get("skills", [])
        in_tex_skills = [s for s in r_skills if s in resume_skills]
        words = [w for w in re.findall(r"[a-z0-9+#.-]{3,}", r["text"].lower())
                 if w not in {"with", "and", "the", "for", "from", "into", "using", "that", "this", "will", "have", "your", "work", "experience", "strong", "knowledge", "ability", "build", "building"}]
        hit_words = [w for w in words if w in plain_low]
        reqs_checked.append({
            "text": r["text"],
            "section": r.get("section", "other"),
            "coverage": r.get("coverage", 0),
            "skills": r_skills,
            "skills_in_resume": in_tex_skills,
            "keyword_hits": hit_words[:6],
            "best_evidence": (r.get("evidence") or [None])[0],
        })

    rz = pack.get("resume", {}) or {}
    not_on = []
    for p in rz.get("projects_not_on_resume", []):
        pp = prof_projects.get(p["key"], {})
        not_on.append({
            **p,
            "skills": pp.get("skills", []),
            "loc": pp.get("loc", 0),
            "commits_mine": pp.get("commits_mine", 0),
            "homepage": pp.get("homepage", ""),
        })

    return {
        "job_id": job_id,
        "has_pack": True,
        "job": pack.get("job", {}),
        "score": pack.get("score"),
        "coverage": pack.get("coverage"),
        "skill_fit": pack.get("skill_fit"),
        "resume_skills": sorted(resume_skills),
        "skills_section_order": skills_section_items,
        "jd_covered": jd_covered,
        "jd_addable": jd_addable,
        "jd_missing": jd_missing,
        "lead_with_skills": rz.get("lead_with_skills", []),
        "bullet_order": rz.get("bullet_order", []),
        "projects_not_on_resume": not_on,
        "requirements": reqs_checked,
        "soft_requirements": pack.get("soft_requirements", []),
        "ats_warnings": ats_warnings,
        "pdf_text": pdf_text,
    }


def generate_brief(job_id: str) -> str:
    path = Path(briefmod.write(job_id))
    return path.read_text(encoding="utf-8")


def add_extra_job(cfg: Config, *, url: str, company: str, title: str, kind: str = "intern",
                  note: str = "", jd_text: str = "") -> dict:
    if not (url and company and title):
        raise ValueError("url, company, and title are required")
    if not re.match(r"https?://", url.strip()):
        raise ValueError("job URL must start with http:// or https://")
    rec = jobsmod.add_extra(url.strip(), company.strip(), title.strip(), kind.strip() or "intern", note.strip())
    if jd_text.strip():
        P.jd_cache.mkdir(parents=True, exist_ok=True)
        (P.jd_cache / f"{safe_name(rec['id'])}.txt").write_text(jd_text.strip(), encoding="utf-8")
    # Sync jobs.json quickly (without network refresh) so UI sees it immediately
    got = jobsmod.sync(cfg, refresh=False)
    write_json(P.matches / "jobs.json", got)
    return rec


def profile_payload(cfg: Config) -> dict:
    from . import evidence as evmod
    prof = read_json(P.profile / "profile.json", {}) or {}
    ev = evmod.load_all()
    by_id = {e["id"]: e for e in ev}
    ranked = read_json(P.matches / "ranked.json", []) or []
    acc = read_json(P.profile / "accounts.json", {}) or {}
    return {
        "profile": prof,
        "base": base_sync_status(cfg),
        "evidence_by_id": {eid: {"id": e["id"], "kind": e["kind"], "source": e["source"], "title": e["title"],
                                 "url": e.get("url", ""), "date": e.get("date", ""), "text": truncate(e["text"], 320),
                                 "skills": e.get("skills", [])} for eid, e in by_id.items()},
        "status": {
            "store": cfg.store.get("backend", "local"),
            "embed_model": cfg.embed.get("model"),
            "notes": acc.get("notes", []),
            "evidence_count": len(ev),
            "evidence_files": sorted(f.name for f in P.evidence.glob("*.jsonl")),
            "jobs_matched": len(ranked),
            "jobs_without_jd": sum(1 for x in ranked if not x.get("has_jd")),
            "github_token": bool(cfg.github_token),
        },
    }


def search_evidence(query: str, limit: int = 30) -> list[dict]:
    from . import evidence as evmod
    q = (query or "").strip().lower()
    if not q:
        return []
    words = [w for w in q.split() if w]
    ev = evmod.load_all()
    scored = []
    for e in ev:
        hay = f"{e.get('title', '')} {' '.join(e.get('skills', []))} {e.get('text', '')}".lower()
        hits = sum(1 for w in words if w in hay)
        if hits == len(words):
            title_hits = sum(2 for w in words if w in e.get("title", "").lower())
            skill_hits = sum(2 for w in words if w in " ".join(e.get("skills", [])).lower())
            scored.append((title_hits + skill_hits + hits, e))
    scored.sort(key=lambda x: -x[0])
    return [{
        "id": e["id"],
        "kind": e["kind"],
        "source": e["source"],
        "title": e["title"],
        "url": e.get("url", ""),
        "date": e.get("date", ""),
        "skills": e.get("skills", []),
        "text": truncate(e["text"], 420),
    } for _, e in scored[:limit]]
