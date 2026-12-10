"""Definiert die möglichen Bearbeitungsstatus einer Modulbelegung."""

from enum import Enum


class Bearbeitungsstatus(Enum):
    """Repräsentiert die zulässigen Bearbeitungsstatus eines Moduls."""

    OFFEN = "OFFEN"
    IN_BEARBEITUNG = "IN_BEARBEITUNG"
    ABGESCHLOSSEN = "ABGESCHLOSSEN"
