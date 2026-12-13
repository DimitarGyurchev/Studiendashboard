
"""Repräsentiert einen Studenten und seinen individuellen Studienfortschritt."""

from datetime import date
from decimal import Decimal

from domain.bearbeitungsstatus import Bearbeitungsstatus
from domain.belegung import Belegung
from domain.modul import Modul
from domain.studiengang import Studiengang


class Student:
    """Verwaltet die Studienziele, Modulbelegungen und fachlichen Kennzahlen."""

    def __init__(
        self,
        matrikelnummer: str,
        studienbeginn: date,
        geplante_studiendauer_monate: int,
        zielnote: Decimal,
        studiengang: Studiengang
    ) -> None:
        """Initialisiert einen Studenten mit seinen individuellen Studienzielen."""

        if (
            not isinstance(matrikelnummer, str)
            or not matrikelnummer.strip()
        ):
            raise ValueError(
                "Die Matrikelnummer darf nicht leer sein."
            )

        if not isinstance(studiengang, Studiengang):
            raise ValueError(
                "Ein Student muss einem gültigen Studiengang zugeordnet sein."
            )

        self.matrikelnummer = matrikelnummer.strip()
        self.studienbeginn = studienbeginn
        self.geplante_studiendauer_monate = geplante_studiendauer_monate
        self.zielnote = zielnote

        self._studiengang = studiengang
        self._belegungen: list[Belegung] = []

    @property
    def studienbeginn(self) -> date:
        """Gibt das Datum des Studienbeginns zurück."""
        return self._studienbeginn

    @studienbeginn.setter
    def studienbeginn(self, wert: date) -> None:
        """Setzt den Studienbeginn nach erfolgreicher Validierung."""

        if type(wert) is not date:
            raise ValueError(
                "Der Studienbeginn muss ein gültiges Datum sein."
            )

        self._studienbeginn = wert

    @property
    def geplante_studiendauer_monate(self) -> int:
        """Gibt die geplante Studiendauer in Monaten zurück."""
        return self._geplante_studiendauer_monate

    @geplante_studiendauer_monate.setter
    def geplante_studiendauer_monate(self, wert: int) -> None:
        """Validiert und setzt die geplante Studiendauer."""

        if type(wert) is not int or wert <= 0:
            raise ValueError(
                "Die geplante Studiendauer muss positiv sein."
            )

        self._geplante_studiendauer_monate = wert

    @property
    def zielnote(self) -> Decimal:
        """Gibt den angestrebten Notendurchschnitt zurück."""
        return self._zielnote

    @zielnote.setter
    def zielnote(self, wert: Decimal) -> None:
        """Validiert und setzt den angestrebten Notendurchschnitt."""

        if (
            not isinstance(wert, Decimal)
            or not wert.is_finite()
            or not Decimal("1.0") <= wert <= Decimal("4.0")
        ):
            raise ValueError(
                "Die Zielnote muss zwischen 1,0 und 4,0 liegen."
            )

        self._zielnote = wert

    @property
    def studiengang(self) -> Studiengang:
        """Gibt den zugeordneten Studiengang zurück."""
        return self._studiengang

    @property
    def belegungen(self) -> tuple[Belegung, ...]:
        """Gibt die Modulbelegungen als unveränderbare Sequenz zurück."""
        return tuple(self._belegungen)

    def belege_modul(self, modul: Modul) -> Belegung:
        """Erstellt eine Belegung für ein Modul des eigenen Studiengangs."""

        if not isinstance(modul, Modul):
            raise ValueError(
                "Es muss ein gültiges Modul angegeben werden."
            )

        if not any(
            studienmodul is modul
            for studienmodul in self._studiengang.module
        ):
            raise ValueError(
                "Das Modul gehört nicht zum Studiengang des Studenten."
            )

        if any(
            belegung.modul.modul_kuerzel == modul.modul_kuerzel
            for belegung in self._belegungen
        ):
            raise ValueError(
                "Das Modul wurde bereits belegt."
            )

        belegung = Belegung(modul)
        self._belegungen.append(belegung)

        return belegung

    def berechne_erreichte_ects(self) -> int:
        """Berechnet die ECTS-Punkte erfolgreich abgeschlossener Module."""

        return sum(
            belegung.modul.ects
            for belegung in self._belegungen
            if belegung.bearbeitungsstatus
            == Bearbeitungsstatus.ABGESCHLOSSEN
        )

    def berechne_studienfortschritt(self) -> Decimal:
        """Berechnet den prozentualen Studienfortschritt anhand der ECTS."""

        return (
            Decimal(self.berechne_erreichte_ects())
            / Decimal(self._studiengang.gesamt_ects)
            * Decimal("100")
        )

    def berechne_notendurchschnitt(self) -> Decimal | None:
        """Berechnet den ECTS-gewichteten Durchschnitt benoteter Leistungen."""

        gewichtete_notensumme = Decimal("0")
        benotete_ects = 0

        for belegung in self._belegungen:
            if (
                belegung.bearbeitungsstatus
                != Bearbeitungsstatus.ABGESCHLOSSEN
            ):
                continue

            pruefungsleistung = belegung.pruefungsleistung

            if (
                pruefungsleistung is None
                or pruefungsleistung.note is None
            ):
                continue

            ects = belegung.modul.ects

            gewichtete_notensumme += pruefungsleistung.note * ects
            benotete_ects += ects

        if benotete_ects == 0:
            return None

        return gewichtete_notensumme / Decimal(benotete_ects)

    def berechne_vergangene_monate(
        self,
        stand: date
    ) -> int:
        """Berechnet die seit Studienbeginn vergangenen vollen Monate."""

        if type(stand) is not date:
            raise ValueError(
                "Der Stichtag muss ein gültiges Datum sein."
            )

        vergangene_monate = (
            (stand.year - self.studienbeginn.year) * 12
            + stand.month
            - self.studienbeginn.month
        )

        if stand.day < self.studienbeginn.day:
            vergangene_monate -= 1

        return max(0, vergangene_monate)

    def berechne_verbleibende_studiendauer(
        self,
        stand: date
    ) -> int:
        """Berechnet die verbleibende Studiendauer in vollen Monaten."""

        return max(
            0,
            self.geplante_studiendauer_monate
            - self.berechne_vergangene_monate(stand)
        )
