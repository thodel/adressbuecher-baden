"""Verknüpfung mit HLS/Wikidata (scripts/82_normdaten.py, 83_geprueft.py) und der geprüfte Bestand."""

import csv
import importlib
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
nd = importlib.import_module("82_normdaten")
pa = importlib.import_module("84_paare")
gp = importlib.import_module("83_geprueft")


def read(p):
    return list(csv.DictReader((ROOT / p).open(encoding="utf-8")))


class Contradiction(unittest.TestCase):
    def test_craft_against_field(self):
        self.assertTrue(nd.contradicts("Sattlermeister", "Wissenschaft|Agronom"))
        self.assertTrue(nd.contradicts("Tapezierer", "Bildung und Wissenschaft"))
        self.assertFalse(nd.contradicts("Seminardirektor", "Bildung und Wissenschaft"))
        self.assertFalse(nd.contradicts("Wickler", "Politik"))
        self.assertFalse(nd.contradicts("Schlosser", ""))


class Build(unittest.TestCase):
    E = {"a": {"section": "einwohner", "volume": "1910", "surname": "Brown", "alliance_name": "Nathan", "forename": "C.",
               "occupation_raw": "Ingenieur", "heading": "", "origin_raw": ""}}
    P = {x: {"qid": f"Q{x}", "label": x, "birth": "1863-06-17", "death": "", "gnd": "", "occupations": ""} for x in "12"}

    def check(self, hls, verdict):
        return {"hls_id": hls, "qid": "", "name": hls, "verdict": verdict, "entry_ids": "a", "note": "n"}

    def test_tiers(self):
        rows = gp.build([self.check("1", "bestätigt"), self.check("2", "falsch")], self.E, self.P)
        self.assertEqual([(r["qid"], r["tier"], r["surname"], r["birth"]) for r in rows],
                         [("Q1", "wahrscheinlich", "Brown-Nathan", "1863"), ("Q2", "verworfen", "Brown-Nathan", "1863")])

    def test_one_person_per_entry(self):
        with self.assertRaises(SystemExit):
            gp.build([self.check("1", "bestätigt"), self.check("2", "plausibel")], self.E, self.P)


class Pairs(unittest.TestCase):
    def test_street_alone_is_not_enough(self):
        def keeps(ev, a="Laube, Joseph", b="Laube, Joseph"):
            return pa.keeps({"tier": "wahrscheinlich", "evidence": ev}, a, b)
        self.assertTrue(keeps("vorname+3;beruf"))
        self.assertTrue(keeps("vorname+1;allianz;beruf"))
        self.assertFalse(keeps("vorname+3;strasse"))
        self.assertFalse(keeps("vorname+3;beruf", "— Gottlieb, Schneider", "-Meier, Gottlieb, Wwe., Schneiderin"))

    def test_only_mutual_best(self):
        rows = [{"entry_id": "1900-einwohner-1", "other_id": "1910-einwohner-1"},
                {"entry_id": "1910-einwohner-1", "other_id": "1900-einwohner-1"},
                {"entry_id": "1900-einwohner-2", "other_id": "1910-einwohner-1"}]
        self.assertEqual(list(pa.mutual(rows)), [("1900-einwohner-1", "1910-einwohner-1")])


class Published(unittest.TestCase):
    def test_links_follow_the_verdicts(self):
        want = {(e, c["hls_id"] or c["qid"], gp.TIER[c["verdict"]])
                for c in read("data/csv/32_hls_check.csv") for e in c["entry_ids"].split()}
        have = {(r["entry_id"], r["hls_id"] or r["qid"], r["tier"]) for r in read("data/csv/10_authority_links.csv")}
        self.assertEqual(want, have)

    def test_page_shows_no_rejected_person(self):
        shown = {(r["entry_id"], r["qid"]): r["tier"] for r in read("web/normdaten.csv")}
        for r in read("data/csv/10_authority_links.csv"):
            got = shown.get((r["entry_id"], r["qid"]))
            self.assertEqual(got, None if r["tier"] == "verworfen" else "geprüft", r["entry_id"])


if __name__ == "__main__":
    unittest.main()
