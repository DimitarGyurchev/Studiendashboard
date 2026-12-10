
"""Repräsentiert einen Studiengang mit den zugehörigen Modulen."""

from domain.modul import Modul


class Studiengang:
    """Verwaltet die Stammdaten und Module eines Studiengangs."""

    def __init__(
        self,
        studiengang_kuerzel: str,
        bezeichnung: str,
        module: list[Modul]
    ) -> None:
        """Initialisiert einen Studiengang mit mindestens einem Modul."""

        if (
            not isinstance(studiengang_kuerzel, str)
            or not studiengang_kuerzel.strip()
        ):
            raise ValueError(
                "Das Studiengangkuerzel darf nicht leer sein."
            )

        if not isinstance(bezeichnung, str) or not bezeichnung.strip():
            raise ValueError(
                "Die Studiengangbezeichnung darf nicht leer sein."
            )

        if not isinstance(module, list) or not module:
            raise ValueError(
                "Ein Studiengang muss mindestens ein Modul enthalten."
            )

        self.studiengang_kuerzel = studiengang_kuerzel.strip()
        self.bezeichnung = bezeichnung.strip()
        self._module: list[Modul] = []

        for modul in module:
            self.fuege_modul_hinzu(modul)

    @property
    def module(self) -> tuple[Modul, ...]:
        """Gibt die Module als unveränderbare Sequenz zurück."""
        return tuple(self._module)

    @property
    def gesamt_ects(self) -> int:
        """Berechnet die Gesamtzahl der ECTS-Punkte aller Module."""
        return sum(modul.ects for modul in self._module)

    def fuege_modul_hinzu(self, modul: Modul) -> None:
        """Fügt ein Modul nach erfolgreicher Validierung hinzu."""

        if not isinstance(modul, Modul):
            raise ValueError(
                "Es dürfen nur Objekte vom Typ Modul hinzugefügt werden."
            )

        if any(
            vorhandenes_modul.modul_kuerzel == modul.modul_kuerzel
            for vorhandenes_modul in self._module
        ):
            raise ValueError(
                "Ein Modul mit diesem Kuerzel ist bereits vorhanden."
            )

        self._module.append(modul)
