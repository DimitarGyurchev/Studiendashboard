
"""Berechnet und bereitet die Kennzahlen des individuellen Studienfortschritts auf."""

from datetime import date
from decimal import Decimal

from domain.bearbeitungsstatus import Bearbeitungsstatus
from domain.student import Student
from dto.dashboard_kennzahlen_dto import DashboardKennzahlenDTO
from dto.modul_dto import ModulDTO


class StudienfortschrittService:
    """Berechnet fachliche Kennzahlen für die Darstellung im Dashboard."""

    def berechne_geplante_ects(
        self,
        student: Student,
        stand: date
    ) -> Decimal:
        """Berechnet die bis zum Stichtag planmäßig zu erreichenden ECTS."""

        vergangene_monate = student.berechne_vergangene_monate(stand)
        geplante_monate = student.geplante_studiendauer_monate

        anrechenbare_monate = min(
            vergangene_monate,
            geplante_monate
        )

        gesamt_ects = student.studiengang.gesamt_ects

        return (
            Decimal(gesamt_ects * anrechenbare_monate)
            / Decimal(geplante_monate)
        )

    def berechne_ects_abweichung(
        self,
        student: Student,
        stand: date
    ) -> Decimal:
        """Berechnet die Abweichung zwischen erreichten und geplanten ECTS."""

        erreichte_ects = student.berechne_erreichte_ects()
        geplante_ects = self.berechne_geplante_ects(student, stand)

        return Decimal(erreichte_ects) - geplante_ects

    def erstelle_dashboard_werte(
        self,
        student: Student,
        stand: date
    ) -> DashboardKennzahlenDTO:
        """Erstellt die vollständigen Kennzahlen für die Dashboard-View."""

        gesamt_ects = student.studiengang.gesamt_ects
        erreichte_ects = student.berechne_erreichte_ects()
        fehlende_ects = gesamt_ects - erreichte_ects

        module_abgeschlossen = sum(
            1
            for belegung in student.belegungen
            if belegung.bearbeitungsstatus
            == Bearbeitungsstatus.ABGESCHLOSSEN
        )

        module_in_bearbeitung = sum(
            1
            for belegung in student.belegungen
            if belegung.bearbeitungsstatus
            == Bearbeitungsstatus.IN_BEARBEITUNG
        )

        module_offen = (
            len(student.studiengang.module)
            - module_abgeschlossen
            - module_in_bearbeitung
        )

        return DashboardKennzahlenDTO(
            geplante_studiendauer_monate=(
                student.geplante_studiendauer_monate
            ),
            vergangene_monate=(
                student.berechne_vergangene_monate(stand)
            ),
            verbleibende_monate=(
                student.berechne_verbleibende_studiendauer(stand)
            ),
            zielnote=student.zielnote,
            notendurchschnitt=(
                student.berechne_notendurchschnitt()
            ),
            gesamt_ects=gesamt_ects,
            erreichte_ects=erreichte_ects,
            fehlende_ects=fehlende_ects,
            geplante_ects=(
                self.berechne_geplante_ects(student, stand)
            ),
            ects_abweichung=(
                self.berechne_ects_abweichung(student, stand)
            ),
            studienfortschritt=(
                student.berechne_studienfortschritt()
            ),
            module_abgeschlossen=module_abgeschlossen,
            module_in_bearbeitung=module_in_bearbeitung,
            module_offen=module_offen
        )

    def erstelle_modulzeilen(
        self,
        student: Student
    ) -> list[ModulDTO]:
        """Erstellt die Modulübersicht für die Dashboard-View."""

        belegungen_nach_modul = {
            belegung.modul.modul_kuerzel: belegung
            for belegung in student.belegungen
        }

        zeilen: list[ModulDTO] = []

        for modul in student.studiengang.module:
            belegung = belegungen_nach_modul.get(
                modul.modul_kuerzel
            )

            status = Bearbeitungsstatus.OFFEN
            note: Decimal | None = None

            if belegung is not None:
                status = belegung.bearbeitungsstatus

                if belegung.pruefungsleistung is not None:
                    note = belegung.pruefungsleistung.note

            zeilen.append(
                ModulDTO(
                    modul_kuerzel=modul.modul_kuerzel,
                    bezeichnung=modul.bezeichnung,
                    ects=modul.ects,
                    bearbeitungsstatus=status,
                    note=note
                )
            )

        return zeilen
