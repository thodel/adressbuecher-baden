"""Ort und Gemeinde der Einträge (scripts/convert.py)."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from collections import Counter

from convert import clean_street, muni_at, own_alliance, own_surname, place_of  # noqa: E402


class PlaceOf(unittest.TestCase):
    def test_end_of_entry(self):
        self.assertEqual(place_of("Egolf, J. H., Haselstr. 27, Baden ☎"), "Baden")
        self.assertEqual(place_of("Brunner, Wilhelm, Würenlos"), "Würenlos")
        self.assertEqual(place_of("Zweifel & Cie., Baumwollspinnerei, Wettingen H. ☎"), "Wettingen")

    def test_compounds_and_hamlets(self):
        self.assertEqual(place_of("Baumann, Samuel, Vogelsang-Gebenstorf H."), "Gebenstorf")
        self.assertEqual(place_of("— S., Staretschwil-Ober-Rohrdorf"), "Oberrohrdorf")
        self.assertEqual(place_of("Fischer, Joseph, Stetten-Oberdorf"), "Stetten (AG)")
        self.assertEqual(place_of("Brunner, G., Langenstein-Wettingen"), "Wettingen")

    def test_ennetbaden_is_not_baden(self):
        self.assertEqual(place_of("Wegmann & Cie., Kasinostrasse, Ennetbaden H. ☎ 65"), "Ennetbaden")

    def test_unknown(self):
        self.assertEqual(place_of("Meier, Robert, Badstrasse 14 ☎ 338"), "")


class MuniAt(unittest.TestCase):
    def test_sections_1910(self):
        self.assertEqual(muni_at("1910", 64, 61), "Baden")
        self.assertEqual(muni_at("1910", 65, 29), "Bergdietikon")
        self.assertEqual(muni_at("1910", 65, 30), "Birmenstorf (AG)")
        self.assertEqual(muni_at("1910", 69, 5), "Ennetbaden")  # Blatt im Scan vor Fislisbach
        self.assertEqual(muni_at("1910", 75, 10), "Fislisbach")
        self.assertEqual(muni_at("1910", 116, 80), "Würenlos")

    def test_1900(self):
        self.assertEqual(muni_at("1900", 44, 1), "Baden")
        self.assertEqual(muni_at("1900", 58, 4), "Ennetbaden")


class Street(unittest.TestCase):
    def test_place_and_number_are_dropped(self):
        self.assertEqual(clean_street("Bruggerstrasse 25, Baden H.", "25"), "Bruggerstrasse")
        self.assertEqual(clean_street("Römerstrasse, Baden", "9"), "Römerstrasse")
        self.assertEqual(clean_street("Würenlos", ""), "")
        self.assertEqual(clean_street("Hasel, Bruggerstraße", "802"), "Hasel, Bruggerstraße")


class Surname(unittest.TestCase):
    def test_wrong_inheritance_is_replaced(self):
        r = {"surname": "Hegner", "dash_prefix": "1", "text": "Grüter, Alfred."}
        self.assertEqual(own_surname(r), "Grüter")
        r = {"surname": "Ackermann", "dash_prefix": "1", "text": "-Weber, Aug., Obere Halde 24"}
        self.assertEqual(own_surname(r), "Ackermann")


class Alliance(unittest.TestCase):
    VOCAB = Counter({"Moser": 5, "Ehrsam": 1, "Josef": -9, "Hans": -20})

    def check(self, text, inherited, forename):
        r = {"dash_prefix": "1", "text": text, "alliance_name": inherited, "forename": forename}
        return own_alliance(r, self.VOCAB)

    def test_dash_stands_for_the_surname_only(self):
        # nach «Brown-Kronmeier, Herbert»
        self.assertEqual(self.check("— Moser, Erich, Ingenieur, Bahnhofweg 8", "Kronmeier", "Moser, Erich"), ("Moser", "Erich"))
        self.assertEqual(self.check("— Johann, Schlosser, Mäderstrasse 7", "Eichenberger", "Johann"), ("", "Johann"))

    def test_second_forename_is_no_alliance(self):
        self.assertEqual(self.check("— Josef, Gottfried, Fabrikarbeiter", "Geissmann", "Josef, Gottfried"),
                         ("", "Josef, Gottfried"))
        self.assertEqual(self.check("— Hans, Heinrich, Rentier", "Füglister", "Hans, Heinrich"), ("", "Hans, Heinrich"))
        self.assertEqual(self.check("— Söhne, J., Firma, Mercerie", "Weil", "Söhne, J."), ("", "Söhne, J."))

    def test_printed_alliance_stays(self):
        self.assertEqual(self.check("— -Geser, Anna, Sonnenbergstrasse", "Geser", "Anna"), ("Geser", "Anna"))
        self.assertEqual(self.check("— -Herzog, Maria, Magdalena, Witwe", "Bauer-Herzog", "Maria, Magdalena"),
                         ("Herzog", "Maria, Magdalena"))
        self.assertEqual(self.check("-Willi, Kaspar Jos., Mechaniker", "Tobler", "Kaspar Jos."), ("Willi", "Kaspar Jos."))
        self.assertEqual(self.check("— -Walter, Bankbeamter", "Schaffner", "Walter"), ("", "Walter"))
        self.assertEqual(self.check("— Frei, Jakob, Maurermeister", "Frei", "Frei, Jakob"), ("Frei", "Jakob"))


if __name__ == "__main__":
    unittest.main()
