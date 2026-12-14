
"""Integrationstests für das Zusammenspiel der Architekturkomponenten."""

import unittest

from contextlib import redirect_stderr
from datetime import date
from decimal import Decimal
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from application import Application
from controller.dashboard_controller import DashboardController
from domain.bearbeitungsstatus import Bearbeitungsstatus
from domain.modul import Modul
from domain.student import Student
from domain.studiengang import Studiengang
from main import main
from repository.json_repository import JsonRepository
from service.studienfortschritt_service import StudienfortschrittService
from view.dashboard_view import DashboardView


class TestIntegration(unittest.TestCase):
    """Prüft das Zusammenspiel der realen Anwendungskomponenten."""

    def setUp(self) -> None:
        """Erstellt eine unabhängige Testumgebung."""

        self.temporaeres_verzeichnis = TemporaryDirectory()

        self.addCleanup(
            self.temporaeres_verzeichnis.cleanup
        )

        self.dateipfad = Path(
            self.temporaeres_verzeichnis.name
        ) / "testdaten.json"

        self.repository = JsonRepository(
            str(self.dateipfad)
        )

        self.service = StudienfortschrittService()

        self.view = DashboardView()

        self.addCleanup(
            self.view._fenster.destroy
        )

        self.view._fenster.withdraw()

        self.controller = DashboardController(
            self.repository,
            self.service,
            self.view
        )

        self.stand = date(2026, 7, 1)

    def _erstelle_teststudent(self) -> Student:
        """Erstellt ein vollständiges beispielhaftes Studienmodell."""

        modul_python = Modul(
            "M01",
            "Python",
            5
        )

        modul_java = Modul(
            "M02",
            "Java",
            10
        )

        modul_datenbanken = Modul(
            "M03",
            "Datenbanken",
            5
        )

        studiengang = Studiengang(
            "TEST-SE",
            "Softwareentwicklung",
            [
                modul_python,
                modul_java,
                modul_datenbanken
            ]
        )

        student = Student(
            "TEST001",
            date(2025, 1, 1),
            36,
            Decimal("2.0"),
            studiengang
        )

        # Abgeschlossenes Modul

        belegung_python = student.belege_modul(
            modul_python
        )

        belegung_python.beginne_bearbeitung()

        belegung_python.schliesse_ab(
            date(2025, 6, 1),
            Decimal("2.0")
        )

        # Modul in Bearbeitung

        belegung_java = student.belege_modul(
            modul_java
        )

        belegung_java.beginne_bearbeitung()

        # Datenbanken bleibt unbelegt und damit offen.

        return student

    def test_demonstrationsdaten_bis_zur_view(self) -> None:
        """Prüft den Datenfluss der mitgelieferten Beispieldaten."""

        projektverzeichnis = Path(
            __file__
        ).resolve().parents[1]

        dateipfad = (
            projektverzeichnis
            / "data"
            / "studiendaten.json"
        )

        repository = JsonRepository(
            str(dateipfad)
        )

        controller = DashboardController(
            repository,
            self.service,
            self.view
        )

        controller.lade_studiendaten()

        controller.aktualisiere_dashboard(
            self.stand
        )

        self.assertEqual(
            self.view._dauer_wert.cget("text"),
            "18 / 36"
        )

        self.assertEqual(
            self.view._note_wert.cget("text"),
            "2,30"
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
            self.view._soll_wert.cget("text"),
            "90,00 ECTS"
        )

        self.assertEqual(
            self.view._abweichung_wert.cget("text"),
            "-15,00 ECTS – Hinter dem Plan"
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

        self.assertEqual(
            len(self.view._modultabelle.get_children()),
            30
        )

        self.assertEqual(
            self.view._modulanzahl.cget("text"),
            "30 Module insgesamt"
        )

    def test_vollstaendiger_datenfluss(self) -> None:
        """Prüft das Speichern, Laden und Anzeigen eines Studienmodells."""

        student = self._erstelle_teststudent()

        self.repository.speichere_studienmodell(
            student
        )

        self.assertTrue(
            self.dateipfad.is_file()
        )

        self.controller.lade_studiendaten()

        self.controller.aktualisiere_dashboard(
            self.stand
        )

        # Prüfung der Studienkennzahlen

        self.assertEqual(
            self.view._ects_wert.cget("text"),
            "5 / 20 ECTS"
        )

        self.assertEqual(
            self.view._fortschritt_wert.cget("text"),
            "25,00 %"
        )

        self.assertEqual(
            self.view._note_wert.cget("text"),
            "2,00"
        )

        self.assertEqual(
            self.view._note_status.cget("text"),
            "Ziel erreicht"
        )

        self.assertEqual(
            self.view._soll_wert.cget("text"),
            "10,00 ECTS"
        )

        self.assertEqual(
            self.view._abweichung_wert.cget("text"),
            "-5,00 ECTS – Hinter dem Plan"
        )

        # Prüfung der Modulübersicht

        self.assertEqual(
            str(self.view._module_abgeschlossen_wert.cget("text")),
            "1"
        )

        self.assertEqual(
            str(self.view._module_in_bearbeitung_wert.cget("text")),
            "1"
        )

        self.assertEqual(
            str(self.view._module_offen_wert.cget("text")),
            "1"
        )

        eintraege = (
            self.view._modultabelle.get_children()
        )

        self.assertEqual(len(eintraege), 3)

        erwartete_zeilen = [
            ("M01", "Python", "5", "Abgeschlossen", "2,00"),
            ("M02", "Java", "10", "In Bearbeitung", "–"),
            ("M03", "Datenbanken", "5", "Offen", "–")
        ]

        for eintrag, erwartet in zip(
            eintraege,
            erwartete_zeilen
        ):

            werte = tuple(
                str(wert)
                for wert in self.view._modultabelle.item(
                    eintrag,
                    "values"
                )
            )

            self.assertEqual(
                werte,
                erwartet
            )

    def test_aktualisierung_und_persistenz(self) -> None:
        """Prüft eine Statusänderung einschließlich dauerhafter Speicherung."""

        student = self._erstelle_teststudent()

        self.repository.speichere_studienmodell(
            student
        )

        self.controller.lade_studiendaten()

        self.controller.aktualisiere_dashboard(
            self.stand
        )

        # Zugriff auf das tatsächlich geladene Studienmodell

        geladener_student = self.controller._student

        self.assertIsNotNone(geladener_student)

        assert geladener_student is not None

        # Java erfolgreich abschließen

        belegung_java = next(
            belegung
            for belegung in geladener_student.belegungen
            if belegung.modul.modul_kuerzel == "M02"
        )

        belegung_java.schliesse_ab(
            date(2026, 6, 1),
            Decimal("1.7")
        )

        self.controller.aktualisiere_dashboard(
            self.stand
        )

        # Prüfung der aktualisierten Kennzahlen

        self.assertEqual(
            self.view._ects_wert.cget("text"),
            "15 / 20 ECTS"
        )

        self.assertEqual(
            self.view._fortschritt_wert.cget("text"),
            "75,00 %"
        )

        self.assertEqual(
            self.view._note_wert.cget("text"),
            "1,80"
        )

        self.assertEqual(
            self.view._abweichung_wert.cget("text"),
            "+5,00 ECTS – Vor dem Plan"
        )

        self.assertEqual(
            str(self.view._module_abgeschlossen_wert.cget("text")),
            "2"
        )

        self.assertEqual(
            str(self.view._module_in_bearbeitung_wert.cget("text")),
            "0"
        )

        self.assertEqual(
            str(self.view._module_offen_wert.cget("text")),
            "1"
        )

        self.assertEqual(
            len(self.view._modultabelle.get_children()),
            3
        )

        # Aktualisiertes Studienmodell speichern

        self.controller.speichere_studiendaten()

        # Daten erneut aus der JSON-Datei rekonstruieren

        neues_repository = JsonRepository(
            str(self.dateipfad)
        )

        erneut_geladener_student = (
            neues_repository.lade_studienmodell()
        )

        self.assertIsNot(
            erneut_geladener_student,
            geladener_student
        )

        self.assertEqual(
            erneut_geladener_student.berechne_erreichte_ects(),
            15
        )

        self.assertEqual(
            erneut_geladener_student.berechne_notendurchschnitt(),
            Decimal("1.8")
        )

        erneut_geladene_belegung = next(
            belegung
            for belegung in erneut_geladener_student.belegungen
            if belegung.modul.modul_kuerzel == "M02"
        )

        self.assertEqual(
            erneut_geladene_belegung.bearbeitungsstatus,
            Bearbeitungsstatus.ABGESCHLOSSEN
        )

        # Erneutes Laden und Anzeigen über den Controller

        self.controller.lade_studiendaten()

        self.controller.aktualisiere_dashboard(
            self.stand
        )

        self.assertEqual(
            self.view._ects_wert.cget("text"),
            "15 / 20 ECTS"
        )

        self.assertEqual(
            self.view._note_wert.cget("text"),
            "1,80"
        )

        self.assertEqual(
            len(self.view._modultabelle.get_children()),
            3
        )

    def test_application_mit_realen_komponenten(self) -> None:
        """Prüft den vollständigen Start mit realen Komponenten."""

        student = self._erstelle_teststudent()

        self.repository.speichere_studienmodell(
            student
        )

        application = Application(
            str(self.dateipfad)
        )

        with (
            patch(
                "application.DashboardView",
                return_value=self.view
            ),
            patch.object(
                self.view,
                "starte_ereignisschleife"
            ) as ereignisschleife,
            patch(
                "controller.dashboard_controller.date"
            ) as datum_mock
        ):

            datum_mock.today.return_value = self.stand

            application.run()

            ereignisschleife.assert_called_once_with()

        self.assertTrue(
            self.view._oberflaeche_erstellt
        )

        self.assertEqual(
            self.view._ects_wert.cget("text"),
            "5 / 20 ECTS"
        )

        self.assertEqual(
            self.view._dauer_wert.cget("text"),
            "18 / 36"
        )

        self.assertEqual(
            len(self.view._modultabelle.get_children()),
            3
        )

    def test_ungueltige_json_datei(self) -> None:
        """Prüft die Fehlerbehandlung bei einer ungültigen JSON-Datei."""

        self.dateipfad.write_text(
            "{ ungültige JSON-Daten",
            encoding="utf-8"
        )

        fehlerausgabe = StringIO()

        with (
            patch(
                "application.DashboardView",
                return_value=self.view
            ),
            patch.object(
                self.view,
                "starte_ereignisschleife"
            ) as ereignisschleife,
            redirect_stderr(fehlerausgabe)
        ):

            ergebnis = main(
                str(self.dateipfad)
            )

            ereignisschleife.assert_not_called()

        self.assertEqual(
            ergebnis,
            1
        )

        self.assertIn(
            "Die Studiendaten sind ungültig:",
            fehlerausgabe.getvalue()
        )

        self.assertFalse(
            self.view._oberflaeche_erstellt
        )


if __name__ == "__main__":
    unittest.main()
