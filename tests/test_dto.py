
"""Automatisierte Tests der Datenübertragungsobjekte."""

import unittest
from dataclasses import fields, FrozenInstanceError, replace
from decimal import Decimal

from domain.bearbeitungsstatus import Bearbeitungsstatus
from dto.dashboard_kennzahlen_dto import DashboardKennzahlenDTO
from dto.modul_dto import ModulDTO


class TestDashboardKennzahlenDTO(unittest.TestCase):
    """Prüft die Datenstruktur und Unveränderbarkeit der Dashboard-Kennzahlen."""

    def setUp(self) -> None:
        """Erstellt beispielhafte Dashboard-Kennzahlen."""

        self.werte = DashboardKennzahlenDTO(
            geplante_studiendauer_monate=36,
            vergangene_monate=18,
            verbleibende_monate=18,
            zielnote=Decimal("2.0"),
            notendurchschnitt=Decimal("2.3"),
            gesamt_ects=180,
            erreichte_ects=75,
            fehlende_ects=105,
            geplante_ects=Decimal("90"),
            ects_abweichung=Decimal("-15"),
            studienfortschritt=Decimal("41.67"),
            module_abgeschlossen=12,
            module_in_bearbeitung=3,
            module_offen=15
        )

    def test_korrekte_datenuebertragung(self) -> None:
        self.assertEqual(
            self.werte.geplante_studiendauer_monate, 36
        )
        self.assertEqual(self.werte.vergangene_monate, 18)
        self.assertEqual(self.werte.verbleibende_monate, 18)
        self.assertEqual(self.werte.zielnote, Decimal("2.0"))
        self.assertEqual(
            self.werte.notendurchschnitt, Decimal("2.3")
        )
        self.assertEqual(self.werte.gesamt_ects, 180)
        self.assertEqual(self.werte.erreichte_ects, 75)
        self.assertEqual(self.werte.fehlende_ects, 105)
        self.assertEqual(
            self.werte.geplante_ects, Decimal("90")
        )
        self.assertEqual(
            self.werte.ects_abweichung, Decimal("-15")
        )
        self.assertEqual(
            self.werte.studienfortschritt, Decimal("41.67")
        )
        self.assertEqual(self.werte.module_abgeschlossen, 12)
        self.assertEqual(self.werte.module_in_bearbeitung, 3)
        self.assertEqual(self.werte.module_offen, 15)

    def test_fehlender_notendurchschnitt(self) -> None:
        werte = replace(
            self.werte,
            notendurchschnitt=None
        )

        self.assertIsNone(werte.notendurchschnitt)

    def test_unveraenderbarkeit(self) -> None:
        with self.assertRaises(FrozenInstanceError):
            self.werte.erreichte_ects = 100

        self.assertEqual(self.werte.erreichte_ects, 75)

    def test_wertgleichheit(self) -> None:
        gleiche_werte = replace(self.werte)

        self.assertEqual(self.werte, gleiche_werte)
        self.assertIsNot(self.werte, gleiche_werte)

    def test_attributstruktur(self) -> None:
        erwartete_attribute = [
            "geplante_studiendauer_monate",
            "vergangene_monate",
            "verbleibende_monate",
            "zielnote",
            "notendurchschnitt",
            "gesamt_ects",
            "erreichte_ects",
            "fehlende_ects",
            "geplante_ects",
            "ects_abweichung",
            "studienfortschritt",
            "module_abgeschlossen",
            "module_in_bearbeitung",
            "module_offen"
        ]

        self.assertEqual(
            [feld.name for feld in fields(DashboardKennzahlenDTO)],
            erwartete_attribute
        )


class TestModulDTO(unittest.TestCase):
    """Prüft die Datenstruktur und Unveränderbarkeit der Modulübersicht."""

    def setUp(self) -> None:
        """Erstellt ein beispielhaftes abgeschlossenes Modul."""

        self.modul = ModulDTO(
            modul_kuerzel="M01",
            bezeichnung="Python",
            ects=5,
            bearbeitungsstatus=Bearbeitungsstatus.ABGESCHLOSSEN,
            note=Decimal("1.7")
        )

    def test_korrekte_datenuebertragung(self) -> None:
        self.assertEqual(self.modul.modul_kuerzel, "M01")
        self.assertEqual(self.modul.bezeichnung, "Python")
        self.assertEqual(self.modul.ects, 5)
        self.assertIs(
            self.modul.bearbeitungsstatus,
            Bearbeitungsstatus.ABGESCHLOSSEN
        )
        self.assertEqual(self.modul.note, Decimal("1.7"))

    def test_modul_ohne_note(self) -> None:
        for status in Bearbeitungsstatus:
            with self.subTest(status=status):
                modul = ModulDTO(
                    modul_kuerzel="M02",
                    bezeichnung="Projekt",
                    ects=5,
                    bearbeitungsstatus=status,
                    note=None
                )

                self.assertIsNone(modul.note)
                self.assertIs(modul.bearbeitungsstatus, status)

    def test_unveraenderbarkeit(self) -> None:
        with self.assertRaises(FrozenInstanceError):
            self.modul.bearbeitungsstatus = (
                Bearbeitungsstatus.OFFEN
            )

        self.assertIs(
            self.modul.bearbeitungsstatus,
            Bearbeitungsstatus.ABGESCHLOSSEN
        )

    def test_wertgleichheit(self) -> None:
        gleiches_modul = replace(self.modul)

        self.assertEqual(self.modul, gleiches_modul)
        self.assertIsNot(self.modul, gleiches_modul)

    def test_attributstruktur(self) -> None:
        erwartete_attribute = [
            "modul_kuerzel",
            "bezeichnung",
            "ects",
            "bearbeitungsstatus",
            "note"
        ]

        self.assertEqual(
            [feld.name for feld in fields(ModulDTO)],
            erwartete_attribute
        )


if __name__ == "__main__":
    unittest.main()
