
"""Verwaltet die individuelle Belegung und den Bearbeitungsstatus eines Moduls."""

from datetime import date
from decimal import Decimal

from domain.bearbeitungsstatus import Bearbeitungsstatus
from domain.modul import Modul
from domain.pruefungsleistung import Pruefungsleistung


class Belegung:
    """Verwaltet die kontrollierten Zustandsänderungen einer Modulbelegung."""

    def __init__(self, modul: Modul) -> None:
        """Initialisiert eine offene Belegung ohne Prüfungsleistung."""

        if not isinstance(modul, Modul):
            raise ValueError(
                "Eine Belegung muss einem gültigen Modul zugeordnet sein."
            )

        self._modul = modul
        self._bearbeitungsstatus = Bearbeitungsstatus.OFFEN
        self._pruefungsleistung: Pruefungsleistung | None = None

    @property
    def modul(self) -> Modul:
        """Gibt das zugehörige Modul zurück."""
        return self._modul

    @property
    def bearbeitungsstatus(self) -> Bearbeitungsstatus:
        """Gibt den aktuellen Bearbeitungsstatus zurück."""
        return self._bearbeitungsstatus

    @property
    def pruefungsleistung(self) -> Pruefungsleistung | None:
        """Gibt die Prüfungsleistung oder None zurück."""
        return self._pruefungsleistung

    def beginne_bearbeitung(self) -> None:
        """Überführt eine offene Belegung in den Status IN_BEARBEITUNG."""

        if self._bearbeitungsstatus != Bearbeitungsstatus.OFFEN:
            raise ValueError(
                "Nur offene Belegungen können begonnen werden."
            )

        self._bearbeitungsstatus = Bearbeitungsstatus.IN_BEARBEITUNG

    def schliesse_ab(
        self,
        datum: date,
        note: Decimal | None
    ) -> None:
        """Schließt eine Belegung mit einer erfolgreichen Prüfungsleistung ab."""

        if self._bearbeitungsstatus != Bearbeitungsstatus.IN_BEARBEITUNG:
            raise ValueError(
                "Nur Belegungen in Bearbeitung können abgeschlossen werden."
            )

        self._pruefungsleistung = Pruefungsleistung(datum, note)
        self._bearbeitungsstatus = Bearbeitungsstatus.ABGESCHLOSSEN
