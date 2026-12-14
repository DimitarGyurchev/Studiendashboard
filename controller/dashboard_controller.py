
"""Koordiniert die Interaktion zwischen Repository, Service und Dashboard-View."""

from datetime import date

from domain.student import Student
from repository.json_repository import JsonRepository
from service.studienfortschritt_service import StudienfortschrittService
from view.dashboard_view import DashboardView


class DashboardController:
    """Steuert den Ablauf und die Aktualisierung des Studiendashboards."""

    def __init__(
        self,
        repository: JsonRepository,
        service: StudienfortschrittService,
        view: DashboardView
    ) -> None:
        """Initialisiert den Controller mit seinen Abhängigkeiten."""

        self._repository = repository
        self._service = service
        self._view = view

        self._student: Student | None = None

    def starte(self) -> None:
        """Lädt die Studiendaten und initialisiert das Dashboard."""

        self.lade_studiendaten()

        self._view.erstelle_oberflaeche()

        self.aktualisiere_dashboard(date.today())

    def lade_studiendaten(self) -> None:
        """Lädt das Studienmodell über das Repository."""

        self._student = self._repository.lade_studienmodell()

    def aktualisiere_dashboard(
        self,
        stand: date
    ) -> None:
        """Bereitet die aktuellen Studiendaten für die View auf."""

        student = self._student

        if student is None:
            raise RuntimeError(
                "Es wurden noch keine Studiendaten geladen."
            )

        werte = self._service.erstelle_dashboard_werte(
            student,
            stand
        )

        zeilen = self._service.erstelle_modulzeilen(
            student
        )

        self._view.zeige_kennzahlen(werte)
        self._view.zeige_modultabelle(zeilen)

    def speichere_studiendaten(self) -> None:
        """Speichert das aktuelle Studienmodell über das Repository."""

        student = self._student

        if student is None:
            raise RuntimeError(
                "Es wurden noch keine Studiendaten geladen."
            )

        self._repository.speichere_studienmodell(student)
