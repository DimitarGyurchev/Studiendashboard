
"""Automatisierte Tests der grundlegenden Domain-Klassen."""

import unittest
from datetime import date
from decimal import Decimal

from domain.bearbeitungsstatus import Bearbeitungsstatus
from domain.modul import Modul
from domain.pruefungsleistung import Pruefungsleistung


class TestBearbeitungsstatus(unittest.TestCase):
    """Prüft die zulässigen Bearbeitungsstatus."""

    def test_zulaessige_statuswerte(self) -> None:
        self.assertEqual(
            [status.value for status in Bearbeitungsstatus],
            ["OFFEN", "IN_BEARBEITUNG", "ABGESCHLOSSEN"]
        )


class TestModul(unittest.TestCase):
    """Prüft die Stammdaten und Validierung eines Moduls."""

    def test_gueltiges_modul(self) -> None:
        modul = Modul("M01", "Python", 5)

        self.assertEqual(modul.modul_kuerzel, "M01")
        self.assertEqual(modul.bezeichnung, "Python")
        self.assertEqual(modul.ects, 5)

    def test_leerzeichen_entfernen(self) -> None:
        modul = Modul(" M01 ", " Python ", 5)

        self.assertEqual(modul.modul_kuerzel, "M01")
        self.assertEqual(modul.bezeichnung, "Python")

    def test_ungueltige_stammdaten(self) -> None:
        with self.assertRaises(ValueError):
            Modul("", "Python", 5)

        with self.assertRaises(ValueError):
            Modul("M01", "   ", 5)

    def test_ungueltige_ects(self) -> None:
        for wert in [0, -5, 2.5, True, "5"]:
            with self.subTest(wert=wert):
                with self.assertRaises(ValueError):
                    Modul("M01", "Python", wert)

    def test_ects_aendern(self) -> None:
        modul = Modul("M01", "Python", 5)

        modul.ects = 10

        self.assertEqual(modul.ects, 10)

    def test_ungueltige_ects_aenderung(self) -> None:
        modul = Modul("M01", "Python", 5)

        with self.assertRaises(ValueError):
            modul.ects = -10

        self.assertEqual(modul.ects, 5)


class TestPruefungsleistung(unittest.TestCase):
    """Prüft die Validierung und Kapselung einer Prüfungsleistung."""

    def test_benotete_pruefungsleistung(self) -> None:
        leistung = Pruefungsleistung(
            date(2026, 12, 10),
            Decimal("2.3")
        )

        self.assertEqual(
            leistung.abschlussdatum,
            date(2026, 12, 10)
        )
        self.assertEqual(leistung.note, Decimal("2.3"))

    def test_unbenotete_pruefungsleistung(self) -> None:
        leistung = Pruefungsleistung(
            date(2026, 12, 10),
            None
        )

        self.assertIsNone(leistung.note)

    def test_ungueltiges_abschlussdatum(self) -> None:
        with self.assertRaises(ValueError):
            Pruefungsleistung("2026-12-10", Decimal("2.3"))

    def test_ungueltige_note(self) -> None:
        for note in [
            Decimal("0.5"),
            Decimal("5.0"),
            Decimal("NaN"),
            Decimal("Infinity"),
            2.3,
            "2.3"
        ]:
            with self.subTest(note=note):
                with self.assertRaises(ValueError):
                    Pruefungsleistung(date(2026, 12, 10), note)

    def test_schreibgeschuetzte_eigenschaften(self) -> None:
        leistung = Pruefungsleistung(
            date(2026, 12, 10),
            Decimal("2.3")
        )

        with self.assertRaises(AttributeError):
            leistung.note = Decimal("1.0")

        with self.assertRaises(AttributeError):
            leistung.abschlussdatum = date(2026, 12, 11)


if __name__ == "__main__":
    unittest.main()
