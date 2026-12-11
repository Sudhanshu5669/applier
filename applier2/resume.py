"""Compile a tailored resume (.tex under me/resumes/) with Tectonic and check it is one page.

A resume may start with %%PREAMBLE%%, replaced by templates/resume/preamble.tex (Jake's
layout, same as applier). Refuses anything outside me/: resumes are personal.
"""

from __future__ import annotations

import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from .config import ME, ROOT

PREAMBLE = ROOT / "templates" / "resume" / "preamble.tex"


def pages(pdf: Path) -> int:
    try:
        import pypdf
        return len(pypdf.PdfReader(str(pdf)).pages)
    except Exception:
        counts = re.findall(rb"/Count\s+(\d+)", pdf.read_bytes())
        return max((int(c) for c in counts), default=0)


def compile_tex(tex: str | Path) -> dict:
    """Compile a resume .tex under me/ with Tectonic and return build status without exiting on >1 page."""
    tex = Path(tex).resolve()
    if ME.resolve() not in tex.parents:
        raise ValueError(f"refusing to build {tex}: resumes are built only from {ME}")
    if not tex.exists():
        raise FileNotFoundError(f"no such file: {tex}")
    if not shutil.which("tectonic"):
        raise RuntimeError("tectonic is not installed")
    src = tex.read_text(encoding="utf-8").replace("%%PREAMBLE%%", PREAMBLE.read_text(encoding="utf-8"), 1)
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / tex.name
        work.write_text(src, encoding="utf-8")
        r = subprocess.run(["tectonic", "-X", "compile", str(work)], capture_output=True, text=True)
        pdf = work.with_suffix(".pdf")
        if r.returncode != 0 or not pdf.exists():
            return {"ok": False, "pages": 0, "pdf": None, "error": (r.stderr or r.stdout)[-3000:].strip()}
        out = tex.with_suffix(".pdf")
        shutil.copy(pdf, out)
    n = pages(out)
    return {"ok": n == 1, "pages": n, "pdf": out, "error": "" if n == 1 else f"resume is {n} pages; trim to fit one page"}


def build(tex: str | Path) -> Path:
    try:
        res = compile_tex(tex)
    except (ValueError, FileNotFoundError, RuntimeError) as e:
        raise SystemExit(str(e))
    if not res["pdf"]:
        raise SystemExit(f"build failed for {Path(tex).name}:\n{res['error']}")
    n = res["pages"]
    print(f"{res['pdf']} ({n} page{'s' if n != 1 else ''})")
    if n != 1:
        raise SystemExit("resume is longer than one page; trim it")
    return res["pdf"]
