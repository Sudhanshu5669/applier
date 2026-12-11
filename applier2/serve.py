"""Local UI on http://127.0.0.1:<port>: Tailor studio (/), Fit Map, Resume Library, Profile & Evidence, Work Journal.

Standard library only. Requests must carry a localhost Host header (blocks DNS rebinding), and writes must be
JSON from this origin (another site can't post to it without a CORS preflight, which is never answered).
"""

from __future__ import annotations

import json
import re
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from . import journal, resumes_ui, studio
from .config import ROOT, P, Config

STUDIO_PAGE = ROOT / "templates" / "studio.html"
JOURNAL_PAGE = ROOT / "templates" / "journal.html"
RESUMES_PAGE = ROOT / "templates" / "resumes.html"
PROFILE_PAGE = ROOT / "templates" / "profile.html"


def _qp(qs: dict[str, list[str]], key: str, default: str = "") -> str:
    vals = qs.get(key)
    return vals[0] if vals else default


def _safe_dl_name(raw: str, fallback: str) -> str:
    clean = re.sub(r"[^A-Za-z0-9._-]+", "-", (raw or "").strip()).strip("-.")
    if not clean:
        clean = fallback
    if not clean.lower().endswith(".pdf"):
        clean += ".pdf"
    return clean


def _handler(cfg: Config, port: int):
    hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}
    origins = {f"http://{h}" for h in hosts}

    class H(BaseHTTPRequestHandler):
        server_version = "applier2"

        def log_message(self, fmt, *args):
            sys.stderr.write("  %s %s\n" % (self.command, self.path))

        def _send(self, code: int, body: bytes, ctype: str, extra_headers: dict[str, str] | None = None):
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            for k, v in (extra_headers or {}).items():
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(body)

        def _json(self, code: int, data):
            self._send(code, json.dumps(data, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")

        def _ok_host(self) -> bool:
            if self.headers.get("Host", "") not in hosts:
                self._json(403, {"error": "localhost only"})
                return False
            return True

        def _ok_write(self) -> bool:
            if not self._ok_host():
                return False
            origin = self.headers.get("Origin")
            if origin and origin not in origins:
                self._json(403, {"error": "cross-origin write refused"})
                return False
            if not self.headers.get("Content-Type", "").startswith("application/json"):
                self._json(415, {"error": "send JSON"})
                return False
            return True

        def _body(self) -> dict:
            n = int(self.headers.get("Content-Length") or 0)
            if n > 512_000:
                raise ValueError("request too large")
            return json.loads(self.rfile.read(n) or b"{}")

        def do_GET(self):
            if not self._ok_host():
                return
            u = urlparse(self.path)
            path, qs = u.path, parse_qs(u.query)
            try:
                if path == "/":
                    return self._send(200, STUDIO_PAGE.read_bytes(), "text/html; charset=utf-8")
                if path == "/api/studio/base":
                    return self._json(200, {**studio.load_base(cfg), "drafts": studio.list_drafts()})
                if path == "/api/studio/draft":
                    return self._json(200, studio.load_draft(_qp(qs, "id")))
                if path == "/api/studio/file":
                    tex_p, pdf_p, _ = studio._paths(_qp(qs, "id", "draft"))
                    kind = _qp(qs, "kind", "pdf")
                    f = tex_p if kind == "tex" else pdf_p
                    if not f.exists():
                        raise FileNotFoundError(f.name)
                    name = re.sub(r"[^A-Za-z0-9 ._&+-]+", "", _qp(qs, "filename")).strip(" .") or f.stem
                    name += ".tex" if kind == "tex" else ".pdf"
                    disp = ("attachment" if _qp(qs, "download") == "1" else "inline") + f'; filename="{name}"'
                    ctype = "application/x-tex; charset=utf-8" if kind == "tex" else "application/pdf"
                    return self._send(200, f.read_bytes(), ctype, {"Content-Disposition": disp})
                if path in ("/fit", "/dashboard"):
                    f = P.matches / "dashboard.html"
                    if not f.exists():
                        from . import dashboard
                        dashboard.build(cfg)
                    return self._send(200, f.read_bytes(), "text/html; charset=utf-8")
                if path == "/resumes":
                    return self._send(200, RESUMES_PAGE.read_bytes(), "text/html; charset=utf-8")
                if path == "/profile":
                    return self._send(200, PROFILE_PAGE.read_bytes(), "text/html; charset=utf-8")
                if path == "/journal":
                    return self._send(200, JOURNAL_PAGE.read_bytes(), "text/html; charset=utf-8")
                if path == "/api/journal":
                    rows = sorted(journal.entries(), key=lambda r: r["ts"], reverse=True)
                    return self._json(200, {"entries": [{**r, "hints": journal.hints(r["text"], r["links"])} for r in rows]})
                if path == "/api/resumes":
                    return self._json(200, resumes_ui.list_all(cfg))
                if path == "/api/resume":
                    return self._json(200, resumes_ui.get_resume(cfg, _qp(qs, "name"), _qp(qs, "source", "local")))
                if path == "/api/resumes/pdf":
                    source = _qp(qs, "source", "local")
                    if source == "base":
                        pdf_path = cfg.base_resume.with_suffix(".pdf")
                        if not pdf_path.exists():
                            raise FileNotFoundError("base resume.pdf not found")
                    elif source == "archive":
                        pdf_path = resumes_ui._resolve_applier(cfg, _qp(qs, "rel"))
                    else:
                        pdf_path = resumes_ui._resolve_local(_qp(qs, "name"), (".pdf",))
                        if not pdf_path.exists():
                            raise FileNotFoundError(pdf_path.name)
                    dl = _qp(qs, "download")
                    dl_name = _safe_dl_name(_qp(qs, "filename"), pdf_path.name)
                    disp = f'attachment; filename="{dl_name}"' if dl == "1" else f'inline; filename="{dl_name}"'
                    return self._send(200, pdf_path.read_bytes(), "application/pdf", {"Content-Disposition": disp})
                if path == "/api/resumes/diff":
                    return self._json(200, resumes_ui.diff_resumes(
                        cfg, _qp(qs, "name"), _qp(qs, "right_source", "base"), _qp(qs, "right_name")
                    ))
                if path == "/api/resumes/check":
                    return self._json(200, resumes_ui.check_against_job(
                        cfg, _qp(qs, "name"), _qp(qs, "job_id"), _qp(qs, "source", "local")
                    ))
                if path == "/api/profile":
                    return self._json(200, resumes_ui.profile_payload(cfg))
                if path == "/api/evidence/search":
                    return self._json(200, {"results": resumes_ui.search_evidence(_qp(qs, "q"))})
            except FileNotFoundError as e:
                return self._json(404, {"error": f"not found: {e}"})
            except (ValueError, KeyError) as e:
                return self._json(400, {"error": str(e).strip("'\"")})
            except SystemExit as e:
                return self._json(400, {"error": str(e)})
            self._json(404, {"error": "not found"})

        def do_POST(self):
            if not self._ok_write():
                return
            path = urlparse(self.path).path
            try:
                b = self._body()
                if path == "/api/studio/analyze":
                    return self._json(200, studio.analyze(cfg, str(b.get("jd", "")), b["doc"], b.get("bench") or []))
                if path == "/api/studio/tailor":
                    return self._json(200, studio.auto_tailor(b["doc"], b.get("bench") or [], b["analysis"],
                                                             int(b.get("max_projects", 3))))
                if path == "/api/studio/build":
                    res = studio.build(b["doc"], str(b.get("id", "draft")))
                    res.pop("pdf", None)
                    if b.get("jd_skills"):
                        res["coverage"] = studio.coverage(b["jd_skills"], b["doc"])
                    return self._json(200, res)
                if path == "/api/studio/fit":
                    out = studio.fit_one_page(b["doc"], b.get("bench") or [], b.get("analysis"), str(b.get("id", "draft")),
                                              int(b.get("max_projects", 3)))
                    out["build"].pop("pdf", None)
                    return self._json(200, out)
                if path == "/api/studio/save":
                    sid = studio.save_draft(str(b.get("id", "")), {k: b.get(k) for k in
                                           ("company", "title", "jd", "doc", "bench", "analysis")})
                    out = {"id": sid}
                    if b.get("to_library"):
                        res = studio.build(b["doc"], sid)
                        if not res["pdf"]:
                            raise ValueError("build failed: " + res["error"][:300])
                        out["library"] = studio.library_copy(sid, str(b.get("company", "")), str(b.get("title", ""))).name
                    return self._json(200, out)
                if path == "/api/journal":
                    links = b.get("links") or []
                    if isinstance(links, str):
                        links = links.split()
                    return self._json(200, journal.add(str(b.get("text", "")), list(links), b.get("date") or None))
                if path == "/api/journal/delete":
                    journal.remove(str(b.get("id", "")))
                    return self._json(200, {"ok": True})
                if path == "/api/resumes/create":
                    return self._json(200, resumes_ui.create_resume(
                        cfg,
                        name=str(b.get("name", "")),
                        job_id=str(b.get("job_id", "")),
                        from_source=str(b.get("from_source", "base")),
                        from_name=str(b.get("from_name", "")),
                        apply_skill_order=bool(b.get("apply_skill_order", False)),
                        apply_bullet_order=bool(b.get("apply_bullet_order", False)),
                        compile_now=bool(b.get("compile_now", True)),
                    ))
                if path == "/api/resumes/save":
                    return self._json(200, resumes_ui.save_tex(
                        cfg, str(b.get("name", "")), str(b.get("tex", "")), bool(b.get("compile", False))
                    ))
                if path == "/api/resumes/build":
                    return self._json(200, resumes_ui.build_tex(cfg, str(b.get("name", ""))))
                if path == "/api/resumes/meta":
                    return self._json(200, resumes_ui.update_meta(cfg, str(b.get("name", "")), b.get("patch") or b))
                if path == "/api/resumes/mutate":
                    return self._json(200, resumes_ui.mutate_tex(
                        cfg, str(b.get("name", "")), str(b.get("op", "")), b.get("params") or {}
                    ))
                if path == "/api/resumes/delete":
                    resumes_ui.delete_resume(str(b.get("name", "")), bool(b.get("also_pdf", True)))
                    return self._json(200, {"ok": True})
                if path == "/api/resumes/brief":
                    md = resumes_ui.generate_brief(str(b.get("job_id", "")))
                    return self._json(200, {"brief": md})
                if path == "/api/jobs/extra":
                    rec = resumes_ui.add_extra_job(
                        cfg,
                        url=str(b.get("url", "")),
                        company=str(b.get("company", "")),
                        title=str(b.get("title", "")),
                        kind=str(b.get("type", "intern")),
                        note=str(b.get("note", "")),
                        jd_text=str(b.get("jd_text", "")),
                    )
                    return self._json(200, {"job": rec})
                if path == "/api/profile/rebuild":
                    from . import profile
                    profile.build(cfg)
                    return self._json(200, resumes_ui.profile_payload(cfg))
                if path == "/api/dashboard/rebuild":
                    from . import dashboard
                    out = dashboard.build(cfg)
                    return self._json(200, {"ok": True, "path": out})
            except FileNotFoundError as e:
                return self._json(404, {"error": f"not found: {e}"})
            except (ValueError, KeyError) as e:
                return self._json(400, {"error": str(e).strip("'\"")})
            except RuntimeError as e:
                return self._json(500, {"error": str(e)})
            except SystemExit as e:
                return self._json(400, {"error": str(e)})
            self._json(404, {"error": "not found"})

    return H


def run(cfg: Config, port: int = 8765, open_browser: bool = False) -> None:
    from . import dashboard
    try:
        dashboard.build(cfg)  # pick up template changes (and nav links)
    except SystemExit:
        pass  # no matches yet: "/" says so when opened
    srv = ThreadingHTTPServer(("127.0.0.1", port), _handler(cfg, port))
    print(f"Applier UI on http://127.0.0.1:{port}/")
    print(f"  Tailor:   http://127.0.0.1:{port}/")
    print(f"  Fit map:  http://127.0.0.1:{port}/fit")
    print(f"  Library:  http://127.0.0.1:{port}/resumes")
    print(f"  Profile:  http://127.0.0.1:{port}/profile")
    print(f"  Journal:  http://127.0.0.1:{port}/journal")
    print("  Ctrl+C to stop")
    if open_browser:
        import webbrowser
        webbrowser.open(f"http://127.0.0.1:{port}/")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()
