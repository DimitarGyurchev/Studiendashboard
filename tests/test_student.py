
"""Automatisierte Tests der Klasse Student und ihrer fachlichen Kennzahlen."""

import unittest
from datetime import date
from decimal import Decimal

from domain.bearbeitungsstatus import Bearbeitungsstatus
from domain.belegung import Belegung
from domain.modul import Modul
from domain.studiengang import Studiengang
from domain.student import Student


class TestStudent(unittest.TestCase):
    """Prüft die Studienziele, Modulbelegungen und fachlichen Berechnungen."""

    def setUp(self) -> None:
        """Erstellt für jeden Test ein unabhängiges Studienmodell."""

        self.modul1 = Modul("M01", "Python", 5)
        self.modul2 = Modul("M02", "Java", 10)
        self.modul3 = Modul("M03", "Projekt", 5)
        self.modul4 = Modul("M04", "Datenbanken", 10)

        self.studiengang = Studiengang(
            "SE",
            "Softwareentwicklung",
            [
                self.modul1,
                self.modul2,
                self.modul3,
                self.modul4
            ]
        )

        self.student = Student(
            "TEST001",
            date(2025, 1, 15),
            36,
            Decimal("2.0"),
            self.studiengang
        )

    def _schliesse_modul_ab(
        self,
        modul: Modul,
        note: Decimal | None
    ) -> None:
        """Erstellt und beendet eine Modulbelegung für einen Test."""

        belegung = self.student.belege_modul(modul)
        belegung.beginne_bearbeitung()
        belegung.schliesse_ab(date(2026, 6, 1), note)

    # Stammdaten und Validierung

    def test_gueltiger_student(self) -> None:
        self.assertEqual(
            self.student.matrikelnummer, "TEST001"
        )
        self.assertEqual(
            self.student.studienbeginn, date(2025, 1, 15)
        )
        self.assertEqual(
            self.student.geplante_studiendauer_monate, 36
        )
        self.assertEqual(
            self.student.zielnote, Decimal("2.0")
        )
        self.assertIs(
            self.student.studiengang, self.studiengang
        )
        self.assertEqual(len(self.student.belegungen), 0)

    def test_ungueltige_matrikelnummer(self) -> None:
        with self.assertRaises(ValueError):
            Student(
                "   ",
                date(2025, 1, 15),
                36,
                Decimal("2.0"),
                self.studiengang
            )

    def test_ungueltiger_studiengang(self) -> None:
        with self.assertRaises(ValueError):
            Student(
                "TEST001",
                date(2025, 1, 15),
                36,
                Decimal("2.0"),
                None
            )

    def test_ungueltiger_studienbeginn(self) -> None:
        with self.assertRaises(ValueError):
            self.student.studienbeginn = "2025-01-15"

        self.assertEqual(
            self.student.studienbeginn,
            date(2025, 1, 15)
        )

    def test_ungueltige_studiendauer(self) -> None:
        for wert in [0, -12, 2.5, True, "36"]:
            with self.subTest(wert=wert):
                with self.assertRaises(ValueError):
                    self.student.geplante_studiendauer_monate = wert

        self.assertEqual(
            self.student.geplante_studiendauer_monate, 36
        )

    def test_ungueltige_zielnote(self) -> None:
        for note in [
            Decimal("0.5"),
            Decimal("5.0"),
            Decimal("NaN"),
            Decimal("Infinity"),
            2.0,
            None
        ]:
            with self.subTest(note=note):
                with self.assertRaises(ValueError):
                    self.student.zielnote = note

        self.assertEqual(
            self.student.zielnote, Decimal("2.0")
        )

    def test_studienziele_aendern(self) -> None:
        self.student.zielnote = Decimal("1.7")
        self.student.geplante_studiendauer_monate = 48

        self.assertEqual(
            self.student.zielnote, Decimal("1.7")
        )
        self.assertEqual(
            self.student.geplante_studiendauer_monate, 48
        )

    # Assoziationen und Kapselung

    def test_modul_belegen(self) -> None:
        belegung = self.student.belege_modul(self.modul1)

        self.assertIsInstance(belegung, Belegung)
        self.assertIs(belegung.modul, self.modul1)
        self.assertIn(belegung, self.student.belegungen)
        self.assertEqual(len(self.student.belegungen), 1)
        self.assertEqual(
            belegung.bearbeitungsstatus,
            Bearbeitungsstatus.OFFEN
        )

    def test_doppelte_modulbelegung(self) -> None:
        self.student.belege_modul(self.modul1)

        with self.assertRaises(ValueError):
            self.student.belege_modul(self.modul1)

        self.assertEqual(len(self.student.belegungen), 1)

    def test_fremdes_modul_belegen(self) -> None:
        for modul in [
            Modul("M99", "Fremdmodul", 5),
            Modul("M01", "Python", 5)
        ]:
            with self.subTest(modul=modul.modul_kuerzel):
                with self.assertRaises(ValueError):
                    self.student.belege_modul(modul)

        self.assertEqual(len(self.student.belegungen), 0)

    def test_belegungen_gekapselt(self) -> None:
        self.student.belege_modul(self.modul1)

        self.assertIsInstance(
            self.student.belegungen, tuple
        )

        with self.assertRaises(AttributeError):
            self.student.belegungen = ()

        with self.assertRaises(AttributeError):
            self.student.studiengang = self.studiengang

        self.assertEqual(len(self.student.belegungen), 1)

    # Fachliche Kennzahlen

    def test_kennzahlen_ohne_abschluesse(self) -> None:
        belegung = self.student.belege_modul(self.modul1)
        belegung.beginne_bearbeitung()

        self.assertEqual(
            self.student.berechne_erreichte_ects(), 0
        )
        self.assertEqual(
            self.student.berechne_studienfortschritt(),
            Decimal("0")
        )
        self.assertIsNone(
            self.student.berechne_notendurchschnitt()
        )

    def test_erreichte_ects_und_studienfortschritt(self) -> None:
        self._schliesse_modul_ab(
            self.modul1, Decimal("1.7")
        )
        self._schliesse_modul_ab(
            self.modul2, Decimal("2.6")
        )
        self._schliesse_modul_ab(self.modul3, None)

        belegung = self.student.belege_modul(self.modul4)
        belegung.beginne_bearbeitung()

        self.assertEqual(
            self.student.berechne_erreichte_ects(), 20
        )

        fortschritt = self.student.berechne_studienfortschritt()

        self.assertEqual(
            fortschritt.quantize(Decimal("0.01")),
            Decimal("66.67")
        )

    def test_gewichteter_notendurchschnitt(self) -> None:
        self._schliesse_modul_ab(
            self.modul1, Decimal("1.7")
        )
        self._schliesse_modul_ab(
            self.modul2, Decimal("2.6")
        )
        self._schliesse_modul_ab(self.modul3, None)

        self.assertEqual(
            self.student.berechne_notendurchschnitt(),
            Decimal("2.3")
        )

    def test_ausschliesslich_unbenotete_leistungen(self) -> None:
        self._schliesse_modul_ab(self.modul3, None)

        self.assertEqual(
            self.student.berechne_erreichte_ects(), 5
        )
        self.assertIsNone(
            self.student.berechne_notendurchschnitt()
        )

    def test_vollstaendiger_studienfortschritt(self) -> None:
        for modul in self.studiengang.module:
            self._schliesse_modul_ab(
                modul, Decimal("2.0")
            )

        self.assertEqual(
            self.student.berechne_erreichte_ects(), 30
        )
        self.assertEqual(
            self.student.berechne_studienfortschritt(),
            Decimal("100")
        )
        self.assertEqual(
            self.student.berechne_notendurchschnitt(),
            Decimal("2.0")
        )

    # Zeitbezogene Kennzahlen

    def test_verbleibende_studiendauer(self) -> None:
        testfaelle = [
            (date(2024, 12, 1), 36),
            (date(2025, 1, 15), 36),
            (date(2026, 7, 14), 19),
            (date(2026, 7, 15), 18),
            (date(2028, 1, 15), 0),
            (date(2029, 1, 15), 0)
        ]

        for stand, erwartet in testfaelle:
            with self.subTest(stand=stand):
                self.assertEqual(
                    self.student.berechne_verbleibende_studiendauer(
                        stand
                    ),
                    erwartet
                )

    def test_ungueltiger_stichtag(self) -> None:
        with self.assertRaises(ValueError):
            self.student.berechne_verbleibende_studiendauer(
                "2026-07-15"
            )


if __name__ == "__main__":
    unittest.main()
