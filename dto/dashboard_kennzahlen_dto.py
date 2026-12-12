
"""Definiert das Datenübertragungsobjekt für die Dashboard-Kennzahlen."""

from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class DashboardKennzahlenDTO:
    """Überträgt die berechneten Studienkennzahlen an die Dashboard-View."""

    geplante_studiendauer_monate: int
    vergangene_monate: int
    verbleibende_monate: int

    zielnote: Decimal
    notendurchschnitt: Decimal | None

    gesamt_ects: int
    erreichte_ects: int
    fehlende_ects: int
    geplante_ects: Decimal
    ects_abweichung: Decimal
    studienfortschritt: Decimal

    module_abgeschlossen: int
    module_in_bearbeitung: int
    module_offen: int
