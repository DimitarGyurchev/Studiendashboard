
"""Automatisierte Tests des DashboardController."""

import unittest
from datetime import date
from decimal import Decimal
from unittest.mock import Mock, create_autospec, patch, call

from controller.dashboard_controller import DashboardController
from domain.bearbeitungsstatus import Bearbeitungsstatus
from domain.modul import Modul
from domain.studiengang import Studiengang
from domain.student import Student
from dto.dashboard_kennzahlen_dto import DashboardKennzahlenDTO
from dto.modul_dto import ModulDTO
from repository.json_repository import JsonRepository
from service.studienfortschritt_service import StudienfortschrittService
from view.dashboard_view import DashboardView


class TestDashboardController(unittest.TestCase):
    """Prüft die Koordination der beteiligten Architekturkomponenten."""

    def setUp(self) -> None:
        """Erstellt unabhängige Testobjekte und simulierte Abhängigkeiten."""

        # Simulierte Architekturkomponenten

        self.repository = create_autospec(
            JsonRepository,
            instance=True,
            spec_set=True
        )

        self.service = create_autospec(
            StudienfortschrittService,
            instance=True,
            spec_set=True
        )

        self.view = create_autospec(
            DashboardView,
            instance=True,
            spec_set=True
        )

        # Beispielhaftes Studienmodell

        self.modul = Modul("M01", "Python", 5)

        self.studiengang = Studiengang(
            "SE",
            "Softwareentwicklung",
            [self.modul]
        )

        self.student = Student(
            "TEST001",
            date(2025, 1, 1),
            36,
            Decimal("2.0"),
            self.studiengang
        )

        self.stand = date(2026, 7, 1)

        # Beispielhafte Dashboard-Kennzahlen

        self.werte = DashboardKennzahlenDTO(
            geplante_studiendauer_monate=36,
            vergangene_monate=18,
            verbleibende_monate=18,
            zielnote=Decimal("2.0"),
            notendurchschnitt=None,
            gesamt_ects=5,
            erreichte_ects=0,
            fehlende_ects=5,
            geplante_ects=Decimal("2.5"),
            ects_abweichung=Decimal("-2.5"),
            studienfortschritt=Decimal("0"),
            module_abgeschlossen=0,
            module_in_bearbeitung=0,
            module_offen=1
        )

        # Beispielhafte Modulübersicht

        self.zeilen = [
            ModulDTO(
                modul_kuerzel="M01",
                bezeichnung="Python",
                ects=5,
                bearbeitungsstatus=Bearbeitungsstatus.OFFEN,
                note=None
            )
        ]

        # Rückgabewerte der simulierten Komponenten

        self.repository.lade_studienmodell.return_value = (
            self.student
        )

        self.service.erstelle_dashboard_werte.return_value = (
            self.werte
        )

        self.service.erstelle_modulzeilen.return_value = (
            self.zeilen
        )

        # Zu testender Controller

        self.controller = DashboardController(
            self.repository,
            self.service,
            self.view
        )

    def test_initialisierung(self) -> None:
        """Prüft den Initialzustand des Controllers."""

        self.assertIsNone(self.controller._student)

        self.assertIs(
            self.controller._repository,
            self.repository
        )

        self.assertIs(
            self.controller._service,
            self.service
        )

        self.assertIs(
            self.controller._view,
            self.view
        )

        self.repository.lade_studienmodell.assert_not_called()

    def test_lade_studiendaten(self) -> None:
        """Prüft das Laden des Studienmodells."""

        self.controller.lade_studiendaten()

        self.repository.lade_studienmodell.assert_called_once_with()

        self.assertIs(
            self.controller._student,
            self.student
        )

    def test_aktualisiere_dashboard(self) -> None:
        """Prüft die Weitergabe der Daten an Service und View."""

        self.controller.lade_studiendaten()

        self.controller.aktualisiere_dashboard(
            self.stand
        )

        self.service.erstelle_dashboard_werte.assert_called_once_with(
            self.student,
            self.stand
        )

        self.service.erstelle_modulzeilen.assert_called_once_with(
            self.student
        )

        self.view.zeige_kennzahlen.assert_called_once_with(
            self.werte
        )

        self.view.zeige_modultabelle.assert_called_once_with(
            self.zeilen
        )

    def test_speichere_studiendaten(self) -> None:
        """Prüft die Weitergabe des Studienmodells an das Repository."""

        self.controller.lade_studiendaten()

        self.controller.speichere_studiendaten()

        self.repository.speichere_studienmodell.assert_called_once_with(
            self.student
        )

    def test_aktualisierung_ohne_studiendaten(self) -> None:
        """Verhindert eine Aktualisierung ohne geladenes Studienmodell."""

        with self.assertRaises(RuntimeError):
            self.controller.aktualisiere_dashboard(
                self.stand
            )

        self.service.erstelle_dashboard_werte.assert_not_called()
        self.service.erstelle_modulzeilen.assert_not_called()
        self.view.zeige_kennzahlen.assert_not_called()
        self.view.zeige_modultabelle.assert_not_called()

    def test_speichern_ohne_studiendaten(self) -> None:
        """Verhindert das Speichern eines fehlenden Studienmodells."""

        with self.assertRaises(RuntimeError):
            self.controller.speichere_studiendaten()

        self.repository.speichere_studienmodell.assert_not_called()

    def test_startreihenfolge(self) -> None:
        """Prüft die vollständige Reihenfolge beim Anwendungsstart."""

        ablauf = Mock()

        ablauf.attach_mock(
            self.repository,
            "repository"
        )

        ablauf.attach_mock(
            self.service,
            "service"
        )

        ablauf.attach_mock(
            self.view,
            "view"
        )

        with patch(
            "controller.dashboard_controller.date"
        ) as datum_mock:

            datum_mock.today.return_value = self.stand

            self.controller.starte()

            datum_mock.today.assert_called_once_with()

        erwarteter_ablauf = [
            call.repository.lade_studienmodell(),
            call.view.erstelle_oberflaeche(),
            call.service.erstelle_dashboard_werte(
                self.student,
                self.stand
            ),
            call.service.erstelle_modulzeilen(
                self.student
            ),
            call.view.zeige_kennzahlen(
                self.werte
            ),
            call.view.zeige_modultabelle(
                self.zeilen
            )
        ]

        self.assertEqual(
            ablauf.mock_calls,
            erwarteter_ablauf
        )

        self.assertIs(
            self.controller._student,
            self.student
        )

        self.view.starte_ereignisschleife.assert_not_called()

    def test_fehler_beim_anwendungsstart(self) -> None:
        """Prüft das Verhalten bei einer fehlenden JSON-Datei."""

        self.repository.lade_studienmodell.side_effect = (
            FileNotFoundError(
                "Die Studiendatei wurde nicht gefunden."
            )
        )

        with self.assertRaises(FileNotFoundError):
            self.controller.starte()

        self.assertIsNone(self.controller._student)

        self.view.erstelle_oberflaeche.assert_not_called()
        self.view.zeige_kennzahlen.assert_not_called()
        self.view.zeige_modultabelle.assert_not_called()
        self.service.erstelle_dashboard_werte.assert_not_called()
        self.service.erstelle_modulzeilen.assert_not_called()

    def test_fehler_beim_erneuten_laden(self) -> None:
        """Erhält das vorhandene Studienmodell bei einem Ladefehler."""

        self.controller.lade_studiendaten()

        self.repository.lade_studienmodell.side_effect = (
            ValueError("Ungültige Studiendaten.")
        )

        with self.assertRaises(ValueError):
            self.controller.lade_studiendaten()

        self.assertIs(
            self.controller._student,
            self.student
        )

    def test_fehler_beim_speichern(self) -> None:
        """Prüft die Weitergabe eines Fehlers beim Speichern."""

        self.controller.lade_studiendaten()

        self.repository.speichere_studienmodell.side_effect = (
            OSError("Die Datei konnte nicht gespeichert werden.")
        )

        with self.assertRaises(OSError):
            self.controller.speichere_studiendaten()

        self.repository.speichere_studienmodell.assert_called_once_with(
            self.student
        )

        self.assertIs(
            self.controller._student,
            self.student
        )


if __name__ == "__main__":
    unittest.main()
