
"""Repräsentiert den erfolgreichen Leistungsnachweis einer Modulbelegung."""

from datetime import date
from decimal import Decimal


class Pruefungsleistung:
    """Enthält das Abschlussdatum und die optionale Prüfungsnote."""

    def __init__(
        self,
        abschlussdatum: date,
        note: Decimal | None
    ) -> None:
        """Initialisiert eine erfolgreich abgeschlossene Prüfungsleistung."""

        if type(abschlussdatum) is not date:
            raise ValueError(
                "Das Abschlussdatum muss ein gültiges Datum sein."
            )

        if note is not None:
            if not isinstance(note, Decimal):
                raise ValueError(
                    "Die Note muss vom Typ Decimal sein."
                )

            if not note.is_finite() or not (
                Decimal("1.0") <= note <= Decimal("4.0")
            ):
                raise ValueError(
                    "Die Note muss zwischen 1,0 und 4,0 liegen."
                )

        self._abschlussdatum = abschlussdatum
        self._note = note

    @property
    def abschlussdatum(self) -> date:
        """Gibt das Abschlussdatum der Prüfungsleistung zurück."""
        return self._abschlussdatum

    @property
    def note(self) -> Decimal | None:
        """Gibt die Prüfungsnote oder None zurück."""
        return self._note
