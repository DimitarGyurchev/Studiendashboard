
"""Automatisierte Tests der grafischen Benutzeroberfläche."""

import unittest
from dataclasses import replace
from decimal import Decimal

from domain.bearbeitungsstatus import Bearbeitungsstatus
from dto.dashboard_kennzahlen_dto import DashboardKennzahlenDTO
from dto.modul_dto import ModulDTO
from view.dashboard_view import DashboardView


class TestDashboardView(unittest.TestCase):
    """Prüft die Darstellung und Aktualisierung der Dashboard-Daten."""

    def setUp(self) -> None:
        """Erstellt eine unabhängige Dashboard-View für jeden Test."""

        self.view = DashboardView()
        self.addCleanup(self.view._fenster.destroy)

        self.view._fenster.withdraw()
        self.view.erstelle_oberflaeche()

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

        self.zeilen = [
            ModulDTO(
                "M01",
                "Python",
                5,
                Bearbeitungsstatus.ABGESCHLOSSEN,
                Decimal("1.7")
            ),
            ModulDTO(
                "M02",
                "Projekt",
                5,
                Bearbeitungsstatus.ABGESCHLOSSEN,
                None
            ),
            ModulDTO(
                "M03",
                "Java",
                10,
                Bearbeitungsstatus.IN_BEARBEITUNG,
                None
            ),
            ModulDTO(
                "M04",
                "Datenbanken",
                5,
                Bearbeitungsstatus.OFFEN,
                None
            )
        ]

    def test_einmalige_erstellung_der_oberflaeche(self) -> None:
        hauptbereich = self.view._hauptbereich

        self.view.erstelle_oberflaeche()

        self.assertIs(
            hauptbereich,
            self.view._hauptbereich
        )

        self.assertTrue(
            self.view._oberflaeche_erstellt
        )

    def test_darstellung_der_kennzahlen(self) -> None:
        self.view.zeige_kennzahlen(self.werte)

        self.assertEqual(
            self.view._dauer_wert.cget("text"),
            "18 / 36"
        )

        self.assertEqual(
            self.view._dauer_rest.cget("text"),
            "18 Monate verbleibend"
        )

        self.assertEqual(
            self.view._note_wert.cget("text"),
            "2,30"
        )

        self.assertEqual(
            self.view._note_ziel.cget("text"),
            "Zielnote: 2,00"
        )

        self.assertEqual(
            self.view._fortschritt_wert.cget("text"),
            "41,67 %"
        )

        self.assertEqual(
            self.view._ects_wert.cget("text"),
            "75 / 180 ECTS"
        )

        self.assertEqual(
            self.view._ects_rest.cget("text"),
            "105 ECTS verbleibend"
        )

        self.assertEqual(
            float(self.view._dauer_fortschritt.cget("value")),
            18.0
        )

        self.assertEqual(
            float(self.view._dauer_fortschritt.cget("maximum")),
            36.0
        )

        self.assertAlmostEqual(
            float(self.view._ects_fortschritt.cget("value")),
            41.67
        )

        self.assertEqual(
            str(self.view._module_abgeschlossen_wert.cget("text")),
            "12"
        )

        self.assertEqual(
            str(self.view._module_in_bearbeitung_wert.cget("text")),
            "3"
        )

        self.assertEqual(
            str(self.view._module_offen_wert.cget("text")),
            "15"
        )

    def test_darstellung_des_notenstatus(self) -> None:
        testfaelle = [
            (
                Decimal("1.7"),
                "Ziel erreicht",
                "Erfolg.TLabel"
            ),
            (
                Decimal("2.0"),
                "Ziel erreicht",
                "Erfolg.TLabel"
            ),
            (
                Decimal("2.3"),
                "Ziel noch nicht erreicht",
                "Warnung.TLabel"
            ),
            (
                None,
                "Noch keine Bewertung",
                "KennzahlText.TLabel"
            )
        ]

        for note, text, stil in testfaelle:
            with self.subTest(note=note):
                werte = replace(
                    self.werte,
                    notendurchschnitt=note
                )

                self.view.zeige_kennzahlen(werte)

                self.assertEqual(
                    self.view._note_status.cget("text"),
                    text
                )

                self.assertEqual(
                    self.view._note_status.cget("style"),
                    stil
                )

                if note is None:
                    self.assertEqual(
                        self.view._note_wert.cget("text"),
                        "–"
                    )

    def test_soll_ist_vergleich(self) -> None:
        testfaelle = [
            (
                Decimal("90"),
                Decimal("-15"),
                "-15,00 ECTS – Hinter dem Plan",
                "AbweichungNegativ.TLabel"
            ),
            (
                Decimal("75"),
                Decimal("0"),
                "0,00 ECTS – Im Plan",
                "AbweichungNeutral.TLabel"
            ),
            (
                Decimal("60"),
                Decimal("15"),
                "+15,00 ECTS – Vor dem Plan",
                "AbweichungPositiv.TLabel"
            )
        ]

        for soll, abweichung, text, stil in testfaelle:
            with self.subTest(abweichung=abweichung):
                werte = replace(
                    self.werte,
                    geplante_ects=soll,
                    ects_abweichung=abweichung
                )

                self.view.zeige_kennzahlen(werte)

                self.assertEqual(
                    self.view._abweichung_wert.cget("text"),
                    text
                )

                self.assertEqual(
                    self.view._abweichung_wert.cget("style"),
                    stil
                )

                self.assertEqual(
                    float(self.view._soll_fortschritt.cget("value")),
                    float(soll)
                )

                self.assertEqual(
                    float(self.view._ist_fortschritt.cget("value")),
                    75.0
                )

                self.assertEqual(
                    float(self.view._soll_fortschritt.cget("maximum")),
                    180.0
                )

                self.assertEqual(
                    float(self.view._ist_fortschritt.cget("maximum")),
                    180.0
                )

    def test_darstellung_der_modultabelle(self) -> None:
        self.view.zeige_modultabelle(self.zeilen)

        tabelle = self.view._modultabelle
        eintraege = tabelle.get_children()

        self.assertEqual(len(eintraege), 4)

        erwartete_werte = [
            ("M01", "Python", "5", "Abgeschlossen", "1,70"),
            ("M02", "Projekt", "5", "Abgeschlossen", "–"),
            ("M03", "Java", "10", "In Bearbeitung", "–"),
            ("M04", "Datenbanken", "5", "Offen", "–")
        ]

        erwartete_tags = [
            "abgeschlossen",
            "abgeschlossen",
            "in_bearbeitung",
            "offen"
        ]

        for eintrag, erwartet, tag in zip(
            eintraege,
            erwartete_werte,
            erwartete_tags
        ):
            werte = tuple(
                str(wert)
                for wert in tabelle.item(eintrag, "values")
            )

            self.assertEqual(werte, erwartet)

            self.assertIn(
                tag,
                tabelle.item(eintrag, "tags")
            )

        self.assertEqual(
            self.view._modulanzahl.cget("text"),
            "4 Module insgesamt"
        )

    def test_aktualisierung_der_modultabelle(self) -> None:
        self.view.zeige_modultabelle(self.zeilen)
        self.view.zeige_modultabelle(self.zeilen)

        self.assertEqual(
            len(self.view._modultabelle.get_children()),
            4
        )

        self.view.zeige_modultabelle(self.zeilen[:1])

        self.assertEqual(
            len(self.view._modultabelle.get_children()),
            1
        )

        self.assertEqual(
            self.view._modulanzahl.cget("text"),
            "1 Modul insgesamt"
        )

        self.view.zeige_modultabelle([])

        self.assertEqual(
            len(self.view._modultabelle.get_children()),
            0
        )

        self.assertEqual(
            self.view._modulanzahl.cget("text"),
            "0 Module insgesamt"
        )


if __name__ == "__main__":
    unittest.main()
