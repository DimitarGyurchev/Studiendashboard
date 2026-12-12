
"""Automatisierte Tests der Klasse Belegung und ihrer Zustandsübergänge."""

import unittest
from datetime import date
from decimal import Decimal

from domain.bearbeitungsstatus import Bearbeitungsstatus
from domain.belegung import Belegung
from domain.modul import Modul
from domain.pruefungsleistung import Pruefungsleistung


class TestBelegung(unittest.TestCase):
    """Prüft die Komposition, Kapselung und kontrollierten Zustandsänderungen."""

    def setUp(self) -> None:
        """Erstellt für jeden Test eine neue offene Modulbelegung."""

        self.modul = Modul("M01", "Python", 5)
        self.belegung = Belegung(self.modul)
        self.abschlussdatum = date(2026, 12, 10)

    def test_initialer_zustand(self) -> None:
        self.assertIs(self.belegung.modul, self.modul)
        self.assertEqual(
            self.belegung.bearbeitungsstatus,
            Bearbeitungsstatus.OFFEN
        )
        self.assertIsNone(self.belegung.pruefungsleistung)

    def test_ungueltiges_modul(self) -> None:
        with self.assertRaises(ValueError):
            Belegung("Kein Modul")

    def test_bearbeitung_beginnen(self) -> None:
        self.belegung.beginne_bearbeitung()

        self.assertEqual(
            self.belegung.bearbeitungsstatus,
            Bearbeitungsstatus.IN_BEARBEITUNG
        )
        self.assertIsNone(self.belegung.pruefungsleistung)

    def test_bearbeitung_erneut_beginnen(self) -> None:
        self.belegung.beginne_bearbeitung()

        with self.assertRaises(ValueError):
            self.belegung.beginne_bearbeitung()

        self.assertEqual(
            self.belegung.bearbeitungsstatus,
            Bearbeitungsstatus.IN_BEARBEITUNG
        )

    def test_abschluss_mit_note(self) -> None:
        self.belegung.beginne_bearbeitung()
        self.belegung.schliesse_ab(
            self.abschlussdatum,
            Decimal("2.3")
        )

        self.assertEqual(
            self.belegung.bearbeitungsstatus,
            Bearbeitungsstatus.ABGESCHLOSSEN
        )

        leistung = self.belegung.pruefungsleistung

        self.assertIsInstance(leistung, Pruefungsleistung)
        self.assertEqual(leistung.note, Decimal("2.3"))
        self.assertEqual(
            leistung.abschlussdatum,
            self.abschlussdatum
        )

    def test_abschluss_ohne_note(self) -> None:
        self.belegung.beginne_bearbeitung()
        self.belegung.schliesse_ab(
            self.abschlussdatum,
            None
        )

        self.assertEqual(
            self.belegung.bearbeitungsstatus,
            Bearbeitungsstatus.ABGESCHLOSSEN
        )

        leistung = self.belegung.pruefungsleistung

        self.assertIsInstance(leistung, Pruefungsleistung)
        self.assertIsNone(leistung.note)

    def test_abschluss_ohne_bearbeitungsbeginn(self) -> None:
        with self.assertRaises(ValueError):
            self.belegung.schliesse_ab(
                self.abschlussdatum,
                Decimal("2.3")
            )

        self.assertEqual(
            self.belegung.bearbeitungsstatus,
            Bearbeitungsstatus.OFFEN
        )
        self.assertIsNone(self.belegung.pruefungsleistung)

    def test_abschluss_mit_ungueltiger_note(self) -> None:
        self.belegung.beginne_bearbeitung()

        with self.assertRaises(ValueError):
            self.belegung.schliesse_ab(
                self.abschlussdatum,
                Decimal("5.0")
            )

        self.assertEqual(
            self.belegung.bearbeitungsstatus,
            Bearbeitungsstatus.IN_BEARBEITUNG
        )
        self.assertIsNone(self.belegung.pruefungsleistung)

    def test_abschluss_mit_ungueltigem_datum(self) -> None:
        self.belegung.beginne_bearbeitung()

        with self.assertRaises(ValueError):
            self.belegung.schliesse_ab(
                "2026-12-10",
                Decimal("2.3")
            )

        self.assertEqual(
            self.belegung.bearbeitungsstatus,
            Bearbeitungsstatus.IN_BEARBEITUNG
        )
        self.assertIsNone(self.belegung.pruefungsleistung)

    def test_erneuter_abschluss(self) -> None:
        self.belegung.beginne_bearbeitung()
        self.belegung.schliesse_ab(
            self.abschlussdatum,
            Decimal("2.3")
        )

        urspruengliche_leistung = self.belegung.pruefungsleistung

        with self.assertRaises(ValueError):
            self.belegung.schliesse_ab(
                date(2026, 12, 11),
                Decimal("1.0")
            )

        self.assertIs(
            self.belegung.pruefungsleistung,
            urspruengliche_leistung
        )
        self.assertEqual(
            self.belegung.bearbeitungsstatus,
            Bearbeitungsstatus.ABGESCHLOSSEN
        )

    def test_abgeschlossene_belegung_erneut_beginnen(self) -> None:
        self.belegung.beginne_bearbeitung()
        self.belegung.schliesse_ab(
            self.abschlussdatum,
            None
        )

        with self.assertRaises(ValueError):
            self.belegung.beginne_bearbeitung()

        self.assertEqual(
            self.belegung.bearbeitungsstatus,
            Bearbeitungsstatus.ABGESCHLOSSEN
        )

    def test_schreibgeschuetzte_eigenschaften(self) -> None:
        with self.assertRaises(AttributeError):
            self.belegung.bearbeitungsstatus = (
                Bearbeitungsstatus.ABGESCHLOSSEN
            )

        with self.assertRaises(AttributeError):
            self.belegung.pruefungsleistung = Pruefungsleistung(
                self.abschlussdatum,
                Decimal("2.3")
            )

        with self.assertRaises(AttributeError):
            self.belegung.modul = Modul("M02", "Java", 10)

        self.assertEqual(
            self.belegung.bearbeitungsstatus,
            Bearbeitungsstatus.OFFEN
        )
        self.assertIsNone(self.belegung.pruefungsleistung)
        self.assertIs(self.belegung.modul, self.modul)


if __name__ == "__main__":
    unittest.main()
