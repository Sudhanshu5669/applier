#!/usr/bin/env python3
"""Compile a resume .tex to PDF with Tectonic and check it fits on one page.

    python3 scripts/build_resume.py me/resume.tex
    python3 scripts/build_resume.py me/resumes/rubrik-swe-azure.tex

A resume may start with the line %%PREAMBLE%%; it is replaced by
templates/resume/preamble.tex before compiling. The PDF lands next to the .tex.
Refuses to build anything outside this machine's me/ folder: resumes are personal.
"""

import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PREAMBLE = ROOT / "templates" / "resume" / "preamble.tex"


def page_count(pdf):
    if shutil.which("pdfinfo"):
        r = subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True)
        m = re.search(r"^Pages:\s+(\d+)", r.stdout, re.M)
        if m:
            return int(m.group(1))
    try:  # no pdfinfo on Windows; pypdf reads compressed object streams correctly
        import pypdf
        return len(pypdf.PdfReader(str(pdf)).pages)
    except Exception:
        pass
    # XeTeX compresses page objects, so this fallback reads the page tree's /Count.
    counts = re.findall(rb"/Count\s+(\d+)", pdf.read_bytes())
    return max((int(c) for c in counts), default=0)


def build(tex_path):
    tex_path = Path(tex_path).resolve()
    me = (ROOT / "me").resolve()
    if me not in tex_path.parents:
        sys.exit(f"refusing to build {tex_path}: resumes are built only from {me}")
    if not shutil.which("tectonic"):
        sys.exit("tectonic is not installed (brew install tectonic)")
    src = tex_path.read_text()
    src = src.replace("%%PREAMBLE%%", PREAMBLE.read_text(), 1)
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / tex_path.name
        work.write_text(src)
        r = subprocess.run(["tectonic", "-X", "compile", "--keep-logs", str(work)],
                           capture_output=True, text=True)
        pdf = work.with_suffix(".pdf")
        if r.returncode != 0 or not pdf.exists():
            sys.stderr.write(r.stderr[-3000:])
            sys.exit(f"build failed for {tex_path.name}")
        out = tex_path.with_suffix(".pdf")
        shutil.copy(pdf, out)
    pages = page_count(out)
    print(f"{out} ({pages} page{'s' if pages != 1 else ''})")
    if pages != 1:
        sys.exit("resume is longer than one page; trim it")
    return out


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    for p in sys.argv[1:]:
        build(p)
