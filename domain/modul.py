
"""Repräsentiert ein Modul innerhalb eines Studiengangs."""


class Modul:
    """Enthält die fachlichen Stammdaten eines Studienmoduls."""

    def __init__(
        self,
        modul_kuerzel: str,
        bezeichnung: str,
        ects: int
    ) -> None:
        """Initialisiert ein Modul mit seinen Stammdaten."""

        if not isinstance(modul_kuerzel, str) or not modul_kuerzel.strip():
            raise ValueError("Das Modulkuerzel darf nicht leer sein.")

        if not isinstance(bezeichnung, str) or not bezeichnung.strip():
            raise ValueError("Die Modulbezeichnung darf nicht leer sein.")

        self._modul_kuerzel = modul_kuerzel.strip()
        self.bezeichnung = bezeichnung.strip()
        self.ects = ects

    @property
    def modul_kuerzel(self) -> str:
        """Gibt das unveränderliche fachliche Modulkuerzel zurück."""
        return self._modul_kuerzel

    @property
    def ects(self) -> int:
        """Gibt die ECTS-Punkte des Moduls zurück."""
        return self._ects

    @ects.setter
    def ects(self, wert: int) -> None:
        """Setzt die ECTS-Punkte nach erfolgreicher Validierung."""

        if type(wert) is not int or wert <= 0:
            raise ValueError(
                "Die ECTS-Punkte müssen eine positive Ganzzahl sein."
            )

        self._ects = wert
