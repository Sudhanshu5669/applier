#!/usr/bin/env python3
"""Compile a resume .tex to PDF with Tectonic and check it fits on one page.

    python3 scripts/build_resume.py me/resume.tex
    python3 scripts/build_resume.py me/resumes/rubrik-swe-azure.tex
    python3 scripts/build_resume.py --check      # before sending any resume anywhere

Guard: people sometimes replace me/resume.pdf by hand (new project, new bullet) without
touching me/resume.tex. Every tailored resume is built from the .tex, so it would silently
miss the new content. The script keeps the hash of the last me/resume.pdf it built in
me/.resume.pdf.sha256 and refuses to build (or to pass --check) when the PDF no longer
matches. Bring me/resume.tex up to the PDF, then rebuild with --synced: the hand-made PDF
is kept as me/resume-handmade-<date>.pdf and the new hash is recorded.

A resume may start with the line %%PREAMBLE%%; it is replaced by
templates/resume/preamble.tex before compiling. The PDF lands next to the .tex.
Refuses to build anything outside this machine's me/ folder: resumes are personal.
"""

import datetime
import hashlib
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PREAMBLE = ROOT / "templates" / "resume" / "preamble.tex"
BASE_TEX = ROOT / "me" / "resume.tex"
BASE_PDF = ROOT / "me" / "resume.pdf"
STAMP = ROOT / "me" / ".resume.pdf.sha256"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def base_pdf_replaced():
    """True when me/resume.pdf is not the PDF this script last built from me/resume.tex."""
    if not BASE_PDF.exists():
        return False
    return not STAMP.exists() or STAMP.read_text().strip() != sha(BASE_PDF)


def guard(synced):
    if not base_pdf_replaced():
        return
    if not synced:
        sys.exit(
            "STOP: me/resume.pdf was replaced by hand after me/resume.tex was last built.\n"
            "Read me/resume.pdf, bring me/resume.tex (and any tailored copy) up to it, then\n"
            "rerun with --synced. Do not upload or attach any resume until then.")
    keep = ROOT / "me" / f"resume-handmade-{datetime.date.today():%Y-%m-%d}.pdf"
    if not keep.exists():
        shutil.copy(BASE_PDF, keep)
        print(f"kept the hand-made PDF as {keep}")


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
    if out.resolve() == BASE_PDF.resolve():
        STAMP.write_text(sha(BASE_PDF) + "\n")
    return out


if __name__ == "__main__":
    args = sys.argv[1:]
    synced = "--synced" in args
    if "--check" in args:
        if base_pdf_replaced():
            guard(False)
        print("ok: me/resume.pdf matches the last build of me/resume.tex")
        sys.exit(0)
    files = [a for a in args if not a.startswith("--")]
    if not files:
        sys.exit(__doc__)
    guard(synced)
    # Build the base first so later files in the same run see the new stamp.
    files.sort(key=lambda p: Path(p).resolve() != BASE_TEX.resolve())
    for p in files:
        build(p)
