
"""Automatisierte Tests des StudienfortschrittService."""

import unittest
from datetime import date
from decimal import Decimal

from domain.bearbeitungsstatus import Bearbeitungsstatus
from domain.modul import Modul
from domain.studiengang import Studiengang
from domain.student import Student
from dto.dashboard_kennzahlen_dto import DashboardKennzahlenDTO
from dto.modul_dto import ModulDTO
from service.studienfortschritt_service import StudienfortschrittService


class TestStudienfortschrittService(unittest.TestCase):
    """Prüft die SOLL-IST-Berechnungen und die Aufbereitung der DTOs."""

    def setUp(self) -> None:
        """Erstellt ein unabhängiges Studienmodell für jeden Test."""

        self.modul1 = Modul("M01", "Python", 5)
        self.modul2 = Modul("M02", "Java", 10)
        self.modul3 = Modul("M03", "Projekt", 5)
        self.modul4 = Modul("M04", "Datenbanken", 10)
        self.modul5 = Modul("M05", "Softwarearchitektur", 5)
        self.modul6 = Modul("M06", "DevOps", 5)

        self.studiengang = Studiengang(
            "SE",
            "Softwareentwicklung",
            [
                self.modul1,
                self.modul2,
                self.modul3,
                self.modul4,
                self.modul5,
                self.modul6
            ]
        )

        self.student = Student(
            "TEST001",
            date(2025, 1, 1),
            36,
            Decimal("2.0"),
            self.studiengang
        )

        self.service = StudienfortschrittService()
        self.stand = date(2026, 7, 1)

    def _schliesse_modul_ab(
        self,
        modul: Modul,
        note: Decimal | None
    ) -> None:
        """Erstellt und beendet eine Modulbelegung."""

        belegung = self.student.belege_modul(modul)
        belegung.beginne_bearbeitung()
        belegung.schliesse_ab(date(2026, 6, 1), note)

    def _erstelle_beispielbelegungen(self) -> None:
        """Erstellt Modulbelegungen mit unterschiedlichen Statuswerten."""

        self._schliesse_modul_ab(
            self.modul1, Decimal("1.7")
        )
        self._schliesse_modul_ab(
            self.modul2, Decimal("2.6")
        )
        self._schliesse_modul_ab(self.modul3, None)

        belegung = self.student.belege_modul(self.modul4)
        belegung.beginne_bearbeitung()

        self.student.belege_modul(self.modul5)

        # Modul 6 besitzt bewusst keine Belegung.

    # SOLL-IST-Berechnungen

    def test_geplante_ects(self) -> None:
        self.assertEqual(
            self.service.berechne_geplante_ects(
                self.student, self.stand
            ),
            Decimal("20")
        )

    def test_geplante_ects_grenzfaelle(self) -> None:
        testfaelle = [
            (date(2024, 12, 1), Decimal("0")),
            (date(2025, 1, 1), Decimal("0")),
            (date(2028, 1, 1), Decimal("40")),
            (date(2029, 1, 1), Decimal("40"))
        ]

        for stand, erwartet in testfaelle:
            with self.subTest(stand=stand):
                self.assertEqual(
                    self.service.berechne_geplante_ects(
                        self.student, stand
                    ),
                    erwartet
                )

    def test_geplante_ects_mit_nachkommastellen(self) -> None:
        geplant = self.service.berechne_geplante_ects(
            self.student,
            date(2025, 2, 1)
        )

        self.assertIsInstance(geplant, Decimal)

        self.assertEqual(
            geplant.quantize(Decimal("0.01")),
            Decimal("1.11")
        )

    def test_ects_abweichung(self) -> None:
        self._erstelle_beispielbelegungen()

        testfaelle = [
            (date(2026, 4, 1), Decimal("3.33")),
            (date(2026, 7, 1), Decimal("0.00")),
            (date(2026, 10, 1), Decimal("-3.33"))
        ]

        for stand, erwartet in testfaelle:
            with self.subTest(stand=stand):
                abweichung = (
                    self.service.berechne_ects_abweichung(
                        self.student, stand
                    )
                )

                self.assertEqual(
                    abweichung.quantize(Decimal("0.01")),
                    erwartet
                )

    # Dashboard-Kennzahlen

    def test_vollstaendige_dashboard_kennzahlen(self) -> None:
        self._erstelle_beispielbelegungen()

        werte = self.service.erstelle_dashboard_werte(
            self.student, self.stand
        )

        erwartet = DashboardKennzahlenDTO(
            geplante_studiendauer_monate=36,
            vergangene_monate=18,
            verbleibende_monate=18,
            zielnote=Decimal("2.0"),
            notendurchschnitt=Decimal("2.3"),
            gesamt_ects=40,
            erreichte_ects=20,
            fehlende_ects=20,
            geplante_ects=Decimal("20"),
            ects_abweichung=Decimal("0"),
            studienfortschritt=Decimal("50"),
            module_abgeschlossen=3,
            module_in_bearbeitung=1,
            module_offen=2
        )

        self.assertIsInstance(
            werte, DashboardKennzahlenDTO
        )
        self.assertEqual(werte, erwartet)

    def test_dashboard_ohne_belegungen(self) -> None:
        werte = self.service.erstelle_dashboard_werte(
            self.student, self.stand
        )

        self.assertEqual(werte.erreichte_ects, 0)
        self.assertEqual(werte.fehlende_ects, 40)
        self.assertEqual(
            werte.studienfortschritt, Decimal("0")
        )
        self.assertIsNone(werte.notendurchschnitt)
        self.assertEqual(werte.module_abgeschlossen, 0)
        self.assertEqual(werte.module_in_bearbeitung, 0)
        self.assertEqual(werte.module_offen, 6)

        self.assertEqual(
            werte.ects_abweichung, Decimal("-20")
        )

    def test_vollstaendig_abgeschlossenes_studium(self) -> None:
        for modul in self.studiengang.module:
            self._schliesse_modul_ab(
                modul, Decimal("2.0")
            )

        werte = self.service.erstelle_dashboard_werte(
            self.student, self.stand
        )

        self.assertEqual(werte.erreichte_ects, 40)
        self.assertEqual(werte.fehlende_ects, 0)
        self.assertEqual(
            werte.studienfortschritt, Decimal("100")
        )
        self.assertEqual(
            werte.notendurchschnitt, Decimal("2.0")
        )
        self.assertEqual(werte.module_abgeschlossen, 6)
        self.assertEqual(werte.module_in_bearbeitung, 0)
        self.assertEqual(werte.module_offen, 0)

    def test_ueberschrittene_studiendauer(self) -> None:
        self._erstelle_beispielbelegungen()

        werte = self.service.erstelle_dashboard_werte(
            self.student,
            date(2029, 1, 1)
        )

        self.assertEqual(werte.vergangene_monate, 48)
        self.assertEqual(werte.verbleibende_monate, 0)
        self.assertEqual(
            werte.geplante_ects, Decimal("40")
        )
        self.assertEqual(
            werte.ects_abweichung, Decimal("-20")
        )

    # Modulübersicht

    def test_vollstaendige_moduluebersicht(self) -> None:
        self._erstelle_beispielbelegungen()

        zeilen = self.service.erstelle_modulzeilen(
            self.student
        )

        erwartet = [
            ModulDTO(
                "M01", "Python", 5,
                Bearbeitungsstatus.ABGESCHLOSSEN,
                Decimal("1.7")
            ),
            ModulDTO(
                "M02", "Java", 10,
                Bearbeitungsstatus.ABGESCHLOSSEN,
                Decimal("2.6")
            ),
            ModulDTO(
                "M03", "Projekt", 5,
                Bearbeitungsstatus.ABGESCHLOSSEN,
                None
            ),
            ModulDTO(
                "M04", "Datenbanken", 10,
                Bearbeitungsstatus.IN_BEARBEITUNG,
                None
            ),
            ModulDTO(
                "M05", "Softwarearchitektur", 5,
                Bearbeitungsstatus.OFFEN,
                None
            ),
            ModulDTO(
                "M06", "DevOps", 5,
                Bearbeitungsstatus.OFFEN,
                None
            )
        ]

        self.assertEqual(len(zeilen), 6)
        self.assertEqual(zeilen, erwartet)

    def test_moduluebersicht_ohne_belegungen(self) -> None:
        zeilen = self.service.erstelle_modulzeilen(
            self.student
        )

        self.assertEqual(len(zeilen), 6)

        for zeile in zeilen:
            with self.subTest(modul=zeile.modul_kuerzel):
                self.assertIsInstance(zeile, ModulDTO)
                self.assertIs(
                    zeile.bearbeitungsstatus,
                    Bearbeitungsstatus.OFFEN
                )
                self.assertIsNone(zeile.note)

    # Aktualisierung und Validierung

    def test_aktualisierung_der_kennzahlen(self) -> None:
        alte_werte = self.service.erstelle_dashboard_werte(
            self.student, self.stand
        )

        alte_zeilen = self.service.erstelle_modulzeilen(
            self.student
        )

        self._schliesse_modul_ab(
            self.modul1, Decimal("1.7")
        )

        neue_werte = self.service.erstelle_dashboard_werte(
            self.student, self.stand
        )

        neue_zeilen = self.service.erstelle_modulzeilen(
            self.student
        )

        self.assertEqual(alte_werte.erreichte_ects, 0)
        self.assertEqual(neue_werte.erreichte_ects, 5)

        self.assertEqual(alte_werte.module_abgeschlossen, 0)
        self.assertEqual(neue_werte.module_abgeschlossen, 1)

        self.assertIsNone(alte_werte.notendurchschnitt)
        self.assertEqual(
            neue_werte.notendurchschnitt,
            Decimal("1.7")
        )

        self.assertIs(
            alte_zeilen[0].bearbeitungsstatus,
            Bearbeitungsstatus.OFFEN
        )
        self.assertIs(
            neue_zeilen[0].bearbeitungsstatus,
            Bearbeitungsstatus.ABGESCHLOSSEN
        )

        self.assertIsNot(alte_werte, neue_werte)

    def test_ungueltiger_stichtag(self) -> None:
        methoden = [
            self.service.berechne_geplante_ects,
            self.service.berechne_ects_abweichung,
            self.service.erstelle_dashboard_werte
        ]

        for methode in methoden:
            with self.subTest(methode=methode.__name__):
                with self.assertRaises(ValueError):
                    methode(self.student, "2026-07-01")


if __name__ == "__main__":
    unittest.main()
