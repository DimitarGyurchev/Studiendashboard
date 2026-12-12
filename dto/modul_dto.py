
"""Definiert das Datenübertragungsobjekt für die Modulübersicht."""

from dataclasses import dataclass
from decimal import Decimal

from domain.bearbeitungsstatus import Bearbeitungsstatus


@dataclass(frozen=True)
class ModulDTO:
    """Überträgt die Informationen eines Moduls an die Dashboard-View."""

    modul_kuerzel: str
    bezeichnung: str
    ects: int
    bearbeitungsstatus: Bearbeitungsstatus
    note: Decimal | None
