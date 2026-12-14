
"""Initialisiert und startet die Studiendashboard-Anwendung."""

from pathlib import Path

from controller.dashboard_controller import DashboardController
from repository.json_repository import JsonRepository
from service.studienfortschritt_service import StudienfortschrittService
from view.dashboard_view import DashboardView


class Application:
    """Erzeugt und verbindet die Komponenten der Anwendung."""

    def __init__(
        self,
        dateipfad: str | None = None
    ) -> None:
        """Initialisiert den Pfad zur Studiendatei."""

        if dateipfad is None:

            projektverzeichnis = Path(__file__).resolve().parent

            dateipfad = str(
                projektverzeichnis
                / "data"
                / "studiendaten.json"
            )

        self._dateipfad = dateipfad

    def run(self) -> None:
        """Erzeugt die Komponenten und startet die Anwendung."""

        repository = JsonRepository(self._dateipfad)

        service = StudienfortschrittService()

        view = DashboardView()

        controller = DashboardController(
            repository,
            service,
            view
        )

        controller.starte()

        view.starte_ereignisschleife()
