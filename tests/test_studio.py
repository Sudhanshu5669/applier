"""Tests for the tailor studio's pure logic (no model, no Tectonic, no personal data).

Run: .venv/Scripts/python -m unittest discover -s tests -v
"""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from applier2 import studio  # noqa: E402

SAMPLE = r"""%%PREAMBLE%%
\begin{document}

\begin{center}
  \resumeName{Ada Example} \ \vspace{2pt}
  \small Email: \href{mailto:ada@example.com}{ada@example.com}
\end{center}

\section{Education}
\resumeSubHeadingListStart
  \resumeSubheading
    {Example University}{2023 -- 2027}
    {B.Tech in Computer Science - \textbf{CGPA - 9.0}}{Somewhere}
\resumeSubHeadingListEnd

\section{Experience}
\resumeSubHeadingListStart
  \resumeSubheading
    {Acme}{May 2026 -- Present}
    {Intern}{Remote}
  \resumeItemListStart
    \resumeGroupLabel{Bot}
    \resumeItem{Cut cost by \textbf{60\%} and latency by $\sim$25--30\% at R\&D.}
    \resumeItem{Wrote a \textbf{parser}.}
  \resumeItemListEnd
\resumeSubHeadingListEnd

\section{Skills}
\resumeSubHeadingListStart
  \resumeItem{\textbf{Languages:} Python, Go (GoLang), C++}
  \resumeItem{\textbf{Frameworks \& Tools:} FastAPI, Docker, SQL (PostgreSQL, MySQL)}
\resumeSubHeadingListEnd

\section{Projects}
\resumeSubHeadingListStart
  \resumeProjectHeading{\textbf{Alpha} | \emph{Python, FastAPI}}{}
  \resumeItemListStart
    \resumeItem{Built alpha, a thing that does \textbf{stuff}.}
    \resumeItem{Added caching with Redis.}
  \resumeItemListEnd

  \resumeProjectHeading{\textbf{Beta} | \emph{React, Node.js}}{}
  \resumeItemListStart
    \resumeItem{Built beta, a web app.}
  \resumeItemListEnd
\resumeSubHeadingListEnd

\end{document}
"""


class Markup(unittest.TestCase):
    def test_round_trip(self):
        for raw in [r"Cut by \textbf{60\%} at R\&D", r"$\sim$25--30\%", r"snake\_case and \#1",
                    r"plain text"]:
            self.assertEqual(studio.md2tex(studio.tex2md(raw)), raw, raw)

    def test_markup_to_latex(self):
        self.assertEqual(studio.md2tex("**bold** 50% & more_stuff #1"), r"\textbf{bold} 50\% \& more\_stuff \#1")
        self.assertEqual(studio.md2tex("~5x faster"), r"$\sim$5x faster")

    def test_ambiguous_markup_falls_back_to_raw(self):
        raw = r"\textbf{a \emph{b}} c"           # nested emphasis does not survive the markup, so keep the LaTeX
        text, is_raw = studio._field(raw)
        self.assertTrue(is_raw)
        self.assertEqual(text, raw)

    def test_unknown_command_kept(self):
        raw = r"see \href{https://x.org/a_b%20c}{site}"
        self.assertEqual(studio.md2tex(studio.tex2md(raw)), raw)


class Document(unittest.TestCase):
    def test_parse_render_round_trip(self):
        self.assertTrue(studio.roundtrip_ok(SAMPLE))

    def test_parse_shape(self):
        doc = studio.parse(SAMPLE)
        self.assertEqual([s["title"] for s in doc["sections"]], ["Education", "Experience", "Skills", "Projects"])
        exp = doc["sections"][1]["items"][0]
        self.assertEqual([i["type"] for i in exp["items"]], ["group", "bullet", "bullet"])
        self.assertIn("**60%**", exp["items"][1]["text"])
        skills = doc["sections"][2]
        self.assertEqual(skills["kind"], "skills")
        self.assertEqual(skills["items"][1]["cat"], "Frameworks & Tools")
        self.assertIn("SQL (PostgreSQL, MySQL)", skills["items"][1]["chips"])
        self.assertEqual(studio.person_name(doc), "Ada Example")

    def test_edit_and_reorder_render(self):
        doc = studio.parse(SAMPLE)
        projects = doc["sections"][3]["items"]
        projects.reverse()
        projects[1]["items"][0]["text"] = "Rewrote with **100%** more tests"
        tex = studio.render(doc)
        self.assertLess(tex.index("Beta"), tex.index("Alpha"))
        self.assertIn(r"\textbf{100\%}", tex)

    def test_empty_sections_and_entries(self):
        doc = studio.parse(SAMPLE)
        doc["sections"][3]["items"] = []
        self.assertNotIn(r"\section{Projects}", studio.render(doc))
        doc = studio.parse(SAMPLE)
        doc["sections"][3]["items"][1]["items"] = []
        self.assertEqual(studio.render(doc).count(r"\resumeItemListStart"), 2)  # experience + alpha

    def test_unconvertible_text_stays_raw(self):
        tex = SAMPLE.replace("Built beta, a web app.", r"Built {\bfseries beta} for $x_1$.")
        doc = studio.parse(tex)
        self.assertTrue(studio.roundtrip_ok(tex))
        self.assertIn(r"{\bfseries beta}", studio.render(doc))

    def test_download_name(self):
        self.assertEqual(studio.download_name("Ada", "Software Engineer Intern"), "Ada Software Engineer Intern.pdf")
        self.assertEqual(studio.download_name("Ada", ""), "Ada Resume.pdf")
        self.assertNotIn("/", studio.download_name("Ada", "SDE/Intern: <x>"))


class AutoTailor(unittest.TestCase):
    def test_best_projects_first_and_swap_from_bench(self):
        doc = studio.parse(SAMPLE)
        alpha, beta = doc["sections"][3]["items"]
        gamma = {"id": "g1", "type": "entry", "cmd": "proj", "raw": False, "name": "Gamma", "stack": "Go", "tail": "",
                 "items": [{"id": "gb", "type": "bullet", "text": "Built gamma.", "raw": False}]}
        stash = {"id": "st", "type": "entry", "cmd": "proj", "raw": False, "name": "x", "stack": "", "tail": "",
                 "items": [{"id": "sb", "type": "bullet", "text": "old", "raw": False}], "stash": True}
        blk = lambda i, s, bullets=(): {"id": i, "score": s, "bullets": [{"id": b, "score": sc} for b, sc in bullets]}  # noqa: E731
        analysis = {"jd_skills": {"Go": 1.0}, "blocks": [blk(alpha["id"], .2), blk(beta["id"], .4), blk("g1", .9)]}
        out = studio.auto_tailor(doc, [gamma, stash], analysis, max_projects=2)
        names = [e["name"] for e in out["doc"]["sections"][3]["items"]]
        self.assertEqual(names, ["Gamma", "Beta"])
        self.assertTrue(any(e.get("stash") for e in out["bench"]))       # removed bullets stay on the bench
        self.assertEqual([e["name"] for e in out["bench"] if not e.get("stash")], ["Alpha"])
        # skills led by what the posting asks for
        langs = out["doc"]["sections"][2]["items"][0]["chips"]
        self.assertEqual(langs[0], "Go (GoLang)")
        json.dumps(out)

    def test_first_project_bullet_is_pinned(self):
        doc = studio.parse(SAMPLE)
        alpha = doc["sections"][3]["items"][0]
        b0, b1 = alpha["items"]
        analysis = {"jd_skills": {}, "blocks": [{"id": alpha["id"], "score": .5,
                                                  "bullets": [{"id": b0["id"], "score": .1}, {"id": b1["id"], "score": .9}]}]}
        out = studio.auto_tailor(doc, [], analysis)
        ids = [i["id"] for i in out["doc"]["sections"][3]["items"][0]["items"]]
        self.assertEqual(ids[0], b0["id"])


class FitOnePage(unittest.TestCase):
    def test_weakest_projects_go_first_then_bullets(self):
        doc = studio.parse(SAMPLE)
        sec = doc["sections"][3]
        for n in "Gamma", "Delta":
            sec["items"].append({"id": n, "type": "entry", "cmd": "proj", "raw": False, "name": n, "stack": "", "tail": "",
                                 "items": [{"id": n + "1", "type": "bullet", "text": "x", "raw": False},
                                           {"id": n + "2", "type": "bullet", "text": "y", "raw": False}]})
        ids = [e["id"] for e in sec["items"]]
        analysis = {"blocks": [{"id": i, "score": s, "bullets": []} for i, s in zip(ids, (.9, .8, .1, .2))]}
        # a fake builder: one page once the projects section has at most 2 projects and 4 bullets
        def fake_build(d, sid="draft"):
            ps = next(s for s in d["sections"] if s["title"] == "Projects")["items"]
            n = sum(1 for e in ps for i in e["items"] if i["type"] == "bullet")
            ok = len(ps) <= 2 and n <= 4
            return {"ok": ok, "pages": 1 if ok else 2, "error": "", "tex": "", "pdf": None, "v": 0}
        real, studio.build = studio.build, fake_build
        try:
            out = studio.fit_one_page(doc, [], analysis, max_projects=2)
        finally:
            studio.build = real
        kept = [e["name"] for e in next(s for s in out["doc"]["sections"] if s["title"] == "Projects")["items"]]
        self.assertEqual(kept, ["Alpha", "Beta"])
        self.assertEqual({e["name"] for e in out["bench"]}, {"Gamma", "Delta"})
        self.assertTrue(out["build"]["ok"])


if __name__ == "__main__":
    unittest.main()
