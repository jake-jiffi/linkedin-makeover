"""Tests for the helper scripts and the built app files. Standard library only (Pillow tests skip if it's missing).

    python3 -m unittest discover -s tests -v
"""
import importlib.util
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "skills" / "linkedin-makeover" / "scripts"
ANALYSE = SCRIPTS / "analyse_export.py"
RENDER = SCRIPTS / "render_banner.py"
PATH = SCRIPTS / "credibility_path.py"


def load(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


A = load(ANALYSE)

# A small made-up export. No real person's data.
FILES = {
    "Profile.csv": "First Name,Last Name,Headline,Summary,Industry,Geo Location,Websites\n"
                   'Sam,Rivera,Consultant,"Sam has worked in finance for years. Sam leads teams.",Finance,"Perth, Australia",\n',
    "Positions.csv": "Company Name,Title,Description,Location,Started On,Finished On\n"
                     "Acme,Head of Finance,,Perth,Jan 2022,\n"
                     "Beta,Analyst,Built the models,Perth,Feb 2015,Dec 2021\n",
    "Skills.csv": "Name\nExcel\nFinancial Modeling\nAI\n",
    "Endorsement_Received_Info.csv": "Endorsement Date,Skill Name,Endorser First Name,Endorser Last Name,Endorser Public Url,Endorsement Status\n"
                                     "2014/05/05 01:05:51 UTC,Excel,A,B,x,ACCEPTED\n"
                                     "2025/05/05 01:05:51 UTC,AI,C,D,x,ACCEPTED\n"
                                     "not a date,Excel,E,F,x,ACCEPTED\n",
    "Recommendations_Received.csv": "First Name,Last Name,Company,Job Title,Text,Creation Date,Status\n"
                                    "Lee,Ng,Acme,CEO,Great,\"11/15/25, 2:00 PM\",VISIBLE\n",
    "Connections.csv": "Notes:\n\"Some note about emails, with a comma\"\n\n"
                       "First Name,Last Name,URL,Email Address,Company,Position,Connected On\n"
                       "A,B,u,,,,01 Dec 2026\nC,D,u,,,,15 Mar 2020\n",
    "Shares.csv": "Date,ShareLink,ShareCommentary,SharedUrl,MediaUrl,Visibility\n"
                  "2026-11-30 04:36:53,l,\"AI in finance → what works\",,,MEMBER_NETWORK\n",
    "Inferred Credibility Scores.csv":
        "ScoreType,Topic,Category,Range,2026-11-30,2026-11-26,2026-08-07\n"
        "Notability,,Event speaker,0-5 (integer),,0,0\n"
        "Notability,,Aggregated notability score,0-5 (continuous),,1.13,1.15\n"
        "Knowledge,AI Tools & Applications,Topic score,,-3.65,,-2.37\n"
        "Knowledge,AI Tools & Applications,Topic normalized score,\"1-4 (continuous, 2 decimals)\",1.29,,1.52\n"
        "Knowledge,Operations Management,Topic normalized score,\"1-4 (continuous, 2 decimals)\",2.80,,2.50\n"
        "Knowledge,Finance Ops,Role and scope,1-4 (integer),,4,\n"
        "Knowledge,Finance Ops,Validation and influence,1-4 (integer),,1,\n",
    "messages.csv": "FROM,CONTENT\nsomeone,SECRET-MESSAGE-TEXT\n",
}


class AnalyseTests(unittest.TestCase):
    def setUp(self):
        self.tmp = pathlib.Path(tempfile.mkdtemp())
        self.exp = self.tmp / "export"
        self.exp.mkdir()
        for name, body in FILES.items():
            (self.exp / name).write_text(body, encoding="utf-8")

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def run_cli(self, src, *extra):
        out = self.tmp / "out"
        r = subprocess.run([sys.executable, "-I", str(ANALYSE), str(src), "--out", str(out), *extra],
                           capture_output=True, text=True, env={**os.environ, "PYTHONIOENCODING": "cp1252"})
        self.assertEqual(r.returncode, 0, r.stderr)
        md = (out / "export-summary.md").read_text(encoding="utf-8")
        js = json.loads((out / "export-summary.json").read_text(encoding="utf-8"))
        return md, js

    def test_folder_and_zip_match(self):
        md1, j1 = self.run_cli(self.exp)
        z = self.tmp / "export.zip"
        with zipfile.ZipFile(z, "w") as zf:
            for f in self.exp.iterdir():
                zf.write(f, f"Complete_Export/{f.name}")
        md2, j2 = self.run_cli(z)
        for j in (j1, j2):
            j.pop("generated"); j.pop("files_present")
        self.assertEqual(j1, j2)

    def test_credibility_scores(self):
        _, j = self.run_cli(self.exp)
        cr = j["credibility"]
        ai = next(t for t in cr["topics"] if t["topic"] == "AI Tools & Applications")
        self.assertEqual((ai["first"], ai["latest"]), (1.52, 1.29))
        self.assertEqual(cr["expertise"]["Finance Ops"]["Validation and influence"], 1)
        speaker = next(n for n in cr["notability"] if n["category"] == "Event speaker")
        self.assertEqual(speaker["latest"], 0)

    def test_integer_scores_print_as_integers(self):
        md, _ = self.run_cli(self.exp)
        self.assertIn("| Event speaker | 0-5 (integer) | 0 | **0** |", md)

    def test_focus_matches_word_starts_only(self):
        md, _ = self.run_cli(self.exp, "--focus", "AI,Oper")
        focus = md.split("### Your focus topics")[1].split("###")[0]
        self.assertIn("AI Tools & Applications", focus)
        self.assertIn("Operations Management", focus)
        self.assertNotIn("Campaigns", focus)

    def test_connections_preamble_and_voice(self):
        _, j = self.run_cli(self.exp)
        self.assertEqual(j["connections"]["total"], 2)
        self.assertEqual(j["profile"]["about_voice"], "third person")
        self.assertIn("Head of Finance @ Acme", j["positions_without_description"])

    def test_unparseable_endorsement_dates_are_unknown(self):
        _, j = self.run_cli(self.exp)
        years = dict((str(k), v) for k, v in j["skills"]["endorsements_by_year"])
        self.assertEqual(years.get("unknown"), 1)

    def test_never_reads_messages(self):
        md, j = self.run_cli(self.exp)
        self.assertNotIn("SECRET-MESSAGE-TEXT", md + json.dumps(j))

    def test_basic_export_is_flagged(self):
        (self.exp / "Inferred Credibility Scores.csv").unlink()
        (self.exp / "Shares.csv").unlink()
        md, j = self.run_cli(self.exp)
        self.assertEqual(j["archive"], "basic-or-partial")
        self.assertIn("about 24 hours", md)

    def test_header_only_credibility_file(self):
        (self.exp / "Inferred Credibility Scores.csv").write_text("ScoreType,Topic,Category,Range\n", encoding="utf-8")
        md, _ = self.run_cli(self.exp)
        self.assertIn("has no scores in it", md)

    def test_empty_folder(self):
        empty = self.tmp / "empty"
        empty.mkdir()
        md, _ = self.run_cli(empty)
        self.assertIn("doesn't look like a LinkedIn export", md)


class RenderTests(unittest.TestCase):
    def setUp(self):
        self.tmp = pathlib.Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def run_cli(self, *args):
        return subprocess.run([sys.executable, "-I", str(RENDER), *args], capture_output=True, text=True, cwd=self.tmp)

    def test_no_arguments_is_a_usage_error(self):
        r = self.run_cli()
        self.assertEqual(r.returncode, 2)
        self.assertIn("give an HTML file", r.stderr)
        self.assertNotIn("Canva", r.stdout)

    def test_missing_file_is_a_usage_error(self):
        r = self.run_cli("nope.html")
        self.assertIn("file not found", r.stderr)

    @unittest.skipUnless(importlib.util.find_spec("PIL"), "Pillow not installed")
    def test_pil_mode_size_and_long_headline(self):
        spec = self.tmp / "b.json"
        spec.write_text(json.dumps({"headline": " ".join(["word"] * 150), "chips": ["One", "Two"]}), encoding="utf-8")
        r = self.run_cli("--spec", str(spec), "--out", "b.png")
        self.assertEqual(r.returncode, 0, r.stderr)
        from PIL import Image
        self.assertEqual(Image.open(self.tmp / "b.png").size, (3168, 792))
        self.assertIn("too long", r.stderr)


def summary(ai=1.29, honours=1, snapshot="2026-11-30"):
    """A minimal export-summary.json shaped like analyse_export.py's output."""
    return {"credibility": {
        "last": snapshot,
        "topics": [{"topic": "Corporate Finance & Accounting", "latest": 3.31},
                   {"topic": "AI Tools & Applications", "latest": ai}],
        "notability": [{"category": "Honors", "latest": honours},
                       {"category": "Event speaker", "latest": 0},
                       {"category": "Public reach", "latest": 1},
                       {"category": "Aggregated notability score", "latest": 1.21}],
        "expertise": {"FP&A": {"Validation and influence": 1, "Role and scope": 4}}}}


class PathTests(unittest.TestCase):
    def setUp(self):
        self.tmp = pathlib.Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def run_cli(self, *args):
        return subprocess.run([sys.executable, "-I", str(PATH), *args, "--out", str(self.tmp / "out")],
                              capture_output=True, text=True)

    def write(self, name, data):
        f = self.tmp / name
        f.write_text(json.dumps(data), encoding="utf-8")
        return str(f)

    def plan(self):
        return json.loads((self.tmp / "out" / "credibility-plan.json").read_text(encoding="utf-8"))

    def test_gaps_targets_and_unmatched_focus(self):
        r = self.run_cli(self.write("s.json", summary()), "--focus", "AI Tools,Underwater basketry")
        self.assertEqual(r.returncode, 0, r.stderr)
        gaps = {g["area"]: g for g in self.plan()["gaps"]}
        self.assertEqual(gaps["Topic: AI Tools & Applications"]["target"], 3.31)
        self.assertIn("Notability: Honors", gaps)
        self.assertIn("FP&A: Validation and influence", gaps)
        self.assertNotIn("FP&A: Role and scope", gaps)          # already at target
        self.assertNotIn("Notability: Public reach", gaps)      # not something a plan can act on
        md = (self.tmp / "out" / "credibility-plan.md").read_text(encoding="utf-8")
        self.assertIn('no score called "Underwater basketry"', md)
        self.assertLess(md.index("Honors"), md.index("Event speaker"))  # profile edits first

    def test_rerun_keeps_status_and_target_and_closes_by_score(self):
        self.run_cli(self.write("s1.json", summary()), "--focus", "AI Tools")
        ids = {g["area"]: g["id"] for g in self.plan()["gaps"]}
        r = self.run_cli("--mark", f"{ids['Notability: Event speaker']}=doing: pitched a meetup")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.run_cli(self.write("s2.json", summary(ai=3.5, honours=3, snapshot="2027-03-01")))
        gaps = {g["area"]: g for g in self.plan()["gaps"]}
        ai = gaps["Topic: AI Tools & Applications"]
        self.assertEqual((ai["status"], ai["target"], ai["baseline"], ai["now"]), ("done", 3.31, 1.29, 3.5))
        self.assertEqual(gaps["Notability: Honors"]["status"], "done")
        speaker = gaps["Notability: Event speaker"]
        self.assertEqual(speaker["status"], "doing")
        self.assertIn("pitched a meetup", speaker["notes"][0])
        self.assertEqual(self.plan()["focus"], ["AI Tools"])      # remembered without --focus

    def test_free_text_focus_matches_by_word(self):
        self.run_cli(self.write("s.json", summary()), "--focus", "AI in finance")
        areas = [g["area"] for g in self.plan()["gaps"]]
        self.assertIn("Topic: AI Tools & Applications", areas)
        self.assertEqual(self.plan()["unmatched"], [])

    def test_bad_marks_and_no_scores(self):
        self.run_cli(self.write("s.json", summary()))
        self.assertIn("No gap called", self.run_cli("--mark", "G99=done").stderr)
        self.assertIn("Bad --mark", self.run_cli("--mark", "G1=finished").stderr)
        r = self.run_cli(self.write("e.json", {"credibility": {"empty": True}}))
        self.assertIn("larger archive", r.stderr)


class AppFilesTests(unittest.TestCase):
    def test_app_files_are_up_to_date(self):
        r = subprocess.run([sys.executable, "-I", str(ROOT / "tools" / "build_app_files.py"), "--check"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_skill_zip_has_skill_md_at_folder_top(self):
        with zipfile.ZipFile(ROOT / "app" / "linkedin-makeover-skill.zip") as z:
            names = z.namelist()
        self.assertIn("linkedin-makeover/SKILL.md", names)
        self.assertIn("linkedin-makeover/scripts/credibility_path.py", names)


if __name__ == "__main__":
    unittest.main()
