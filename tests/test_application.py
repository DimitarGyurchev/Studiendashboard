
"""Automatisierte Tests der Application-Klasse und des Einstiegspunktes."""

import os
import unittest

from contextlib import redirect_stderr
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from tkinter import TclError
from unittest.mock import Mock, patch, call

from application import Application
from main import main


class TestApplication(unittest.TestCase):
    """Prüft die Initialisierung und den Start der Anwendung."""

    def test_standard_dateipfad(self) -> None:
        """Prüft die automatische Bestimmung des Standardpfades."""

        application = Application()

        projektverzeichnis = Path(__file__).resolve().parents[1]

        erwarteter_pfad = (
            projektverzeichnis
            / "data"
            / "studiendaten.json"
        )

        self.assertEqual(
            Path(application._dateipfad),
            erwarteter_pfad
        )

        self.assertTrue(erwarteter_pfad.is_file())

    def test_individueller_dateipfad(self) -> None:
        """Prüft die Übernahme eines individuell angegebenen Pfades."""

        dateipfad = "data/testdaten.json"

        application = Application(dateipfad)

        self.assertEqual(
            application._dateipfad,
            dateipfad
        )

    def test_unabhaengigkeit_vom_arbeitsverzeichnis(self) -> None:
        """Prüft den Standardpfad aus einem anderen Arbeitsverzeichnis."""

        erwarteter_pfad = Application()._dateipfad

        urspruengliches_verzeichnis = Path.cwd()

        with TemporaryDirectory() as temporaeres_verzeichnis:

            try:

                os.chdir(temporaeres_verzeichnis)

                application = Application()

                self.assertEqual(
                    application._dateipfad,
                    erwarteter_pfad
                )

            finally:

                os.chdir(urspruengliches_verzeichnis)

    @patch("application.DashboardController")
    @patch("application.DashboardView")
    @patch("application.StudienfortschrittService")
    @patch("application.JsonRepository")
    def test_erzeugung_und_verbindung_der_komponenten(
        self,
        repository_klasse,
        service_klasse,
        view_klasse,
        controller_klasse
    ) -> None:
        """Prüft die Erzeugung und Verbindung aller Komponenten."""

        dateipfad = "data/testdaten.json"

        application = Application(dateipfad)

        application.run()

        repository_klasse.assert_called_once_with(dateipfad)
        service_klasse.assert_called_once_with()
        view_klasse.assert_called_once_with()

        controller_klasse.assert_called_once_with(
            repository_klasse.return_value,
            service_klasse.return_value,
            view_klasse.return_value
        )

        controller_klasse.return_value.starte.assert_called_once_with()

        view_klasse.return_value.starte_ereignisschleife.assert_called_once_with()

    @patch("application.DashboardController")
    @patch("application.DashboardView")
    @patch("application.StudienfortschrittService")
    @patch("application.JsonRepository")
    def test_startreihenfolge(
        self,
        repository_klasse,
        service_klasse,
        view_klasse,
        controller_klasse
    ) -> None:
        """Prüft die Reihenfolge der Initialisierung und des Starts."""

        ablauf = Mock()

        ablauf.attach_mock(
            repository_klasse,
            "repository"
        )

        ablauf.attach_mock(
            service_klasse,
            "service"
        )

        ablauf.attach_mock(
            view_klasse,
            "view"
        )

        ablauf.attach_mock(
            controller_klasse,
            "controller"
        )

        dateipfad = "data/testdaten.json"

        application = Application(dateipfad)

        application.run()

        erwarteter_ablauf = [
            call.repository(dateipfad),
            call.service(),
            call.view(),
            call.controller(
                repository_klasse.return_value,
                service_klasse.return_value,
                view_klasse.return_value
            ),
            call.controller().starte(),
            call.view().starte_ereignisschleife()
        ]

        self.assertEqual(
            ablauf.mock_calls,
            erwarteter_ablauf
        )

    @patch("application.DashboardController")
    @patch("application.DashboardView")
    @patch("application.StudienfortschrittService")
    @patch("application.JsonRepository")
    def test_startfehler_verhindert_ereignisschleife(
        self,
        repository_klasse,
        service_klasse,
        view_klasse,
        controller_klasse
    ) -> None:
        """Verhindert den Start der Ereignisschleife bei einem Ladefehler."""

        controller_klasse.return_value.starte.side_effect = (
            FileNotFoundError("Studiendatei fehlt.")
        )

        application = Application("data/fehlt.json")

        with self.assertRaises(FileNotFoundError):
            application.run()

        controller_klasse.return_value.starte.assert_called_once_with()

        view_klasse.return_value.starte_ereignisschleife.assert_not_called()


class TestMain(unittest.TestCase):
    """Prüft den Einstiegspunkt und die Behandlung von Startfehlern."""

    @patch("main.Application")
    def test_erfolgreicher_programmstart(
        self,
        application_klasse
    ) -> None:
        """Prüft den Rückgabewert bei erfolgreicher Ausführung."""

        ergebnis = main()

        self.assertEqual(ergebnis, 0)

        application_klasse.assert_called_once_with(None)

        application_klasse.return_value.run.assert_called_once_with()

    @patch("main.Application")
    def test_individueller_dateipfad(
        self,
        application_klasse
    ) -> None:
        """Prüft die Weitergabe eines individuellen Dateipfades."""

        dateipfad = "data/testdaten.json"

        ergebnis = main(dateipfad)

        self.assertEqual(ergebnis, 0)

        application_klasse.assert_called_once_with(dateipfad)

        application_klasse.return_value.run.assert_called_once_with()

    @patch("main.Application")
    def test_fehlende_studiendatei(
        self,
        application_klasse
    ) -> None:
        """Prüft die Behandlung einer fehlenden Studiendatei."""

        application_klasse.return_value.run.side_effect = (
            FileNotFoundError("Datei nicht gefunden.")
        )

        fehlerausgabe = StringIO()

        with redirect_stderr(fehlerausgabe):
            ergebnis = main()

        self.assertEqual(ergebnis, 1)

        self.assertIn(
            "Die Studiendatei wurde nicht gefunden:",
            fehlerausgabe.getvalue()
        )

    @patch("main.Application")
    def test_ungueltige_studiendaten(
        self,
        application_klasse
    ) -> None:
        """Prüft die Behandlung ungültiger Studiendaten."""

        application_klasse.return_value.run.side_effect = (
            ValueError("Ungültige JSON-Daten.")
        )

        fehlerausgabe = StringIO()

        with redirect_stderr(fehlerausgabe):
            ergebnis = main()

        self.assertEqual(ergebnis, 1)

        self.assertIn(
            "Die Studiendaten sind ungültig:",
            fehlerausgabe.getvalue()
        )

    @patch("main.Application")
    def test_dateizugriffsfehler(
        self,
        application_klasse
    ) -> None:
        """Prüft die Behandlung eines Dateizugriffsfehlers."""

        application_klasse.return_value.run.side_effect = (
            OSError("Zugriff nicht möglich.")
        )

        fehlerausgabe = StringIO()

        with redirect_stderr(fehlerausgabe):
            ergebnis = main()

        self.assertEqual(ergebnis, 1)

        self.assertIn(
            "Fehler beim Zugriff auf die Studiendatei:",
            fehlerausgabe.getvalue()
        )

    @patch("main.Application")
    def test_fehler_der_grafischen_oberflaeche(
        self,
        application_klasse
    ) -> None:
        """Prüft die Behandlung eines Tkinter-Startfehlers."""

        application_klasse.return_value.run.side_effect = (
            TclError("Grafische Oberfläche nicht verfügbar.")
        )

        fehlerausgabe = StringIO()

        with redirect_stderr(fehlerausgabe):
            ergebnis = main()

        self.assertEqual(ergebnis, 1)

        self.assertIn(
            "Die grafische Oberfläche konnte nicht gestartet werden:",
            fehlerausgabe.getvalue()
        )


if __name__ == "__main__":
    unittest.main()
