
"""Verwaltet die persistente Speicherung des Studienmodells im JSON-Format."""

import json
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

from domain.bearbeitungsstatus import Bearbeitungsstatus
from domain.modul import Modul
from domain.studiengang import Studiengang
from domain.student import Student


class JsonRepository:
    """Speichert und lädt das individuelle Studienmodell."""

    def __init__(self, dateipfad: str) -> None:
        """Initialisiert das Repository mit dem Pfad zur JSON-Datei."""

        self._dateipfad = dateipfad

    def speichere_studienmodell(
        self,
        student: Student
    ) -> None:
        """Serialisiert das Studienmodell und speichert es als JSON-Datei."""

        daten = {
            "student": {
                "matrikelnummer": student.matrikelnummer,
                "studienbeginn": student.studienbeginn.isoformat(),
                "geplante_studiendauer_monate": (
                    student.geplante_studiendauer_monate
                ),
                "zielnote": str(student.zielnote)
            },
            "studiengang": {
                "studiengang_kuerzel": (
                    student.studiengang.studiengang_kuerzel
                ),
                "bezeichnung": student.studiengang.bezeichnung,
                "module": [
                    {
                        "modul_kuerzel": modul.modul_kuerzel,
                        "bezeichnung": modul.bezeichnung,
                        "ects": modul.ects
                    }
                    for modul in student.studiengang.module
                ]
            },
            "belegungen": []
        }

        for belegung in student.belegungen:
            leistung = belegung.pruefungsleistung
            pruefungsdaten = None

            if leistung is not None:
                pruefungsdaten = {
                    "abschlussdatum": (
                        leistung.abschlussdatum.isoformat()
                    ),
                    "note": (
                        str(leistung.note)
                        if leistung.note is not None
                        else None
                    )
                }

            daten["belegungen"].append(
                {
                    "modul_kuerzel": belegung.modul.modul_kuerzel,
                    "bearbeitungsstatus": (
                        belegung.bearbeitungsstatus.value
                    ),
                    "pruefungsleistung": pruefungsdaten
                }
            )

        dateipfad = Path(self._dateipfad)

        json_inhalt = json.dumps(
            daten,
            ensure_ascii=False,
            indent=4
        )

        dateipfad.write_text(
            json_inhalt,
            encoding="utf-8"
        )

    def lade_studienmodell(self) -> Student:
        """Deserialisiert die JSON-Daten und rekonstruiert das Studienmodell."""

        dateipfad = Path(self._dateipfad)

        try:
            json_inhalt = dateipfad.read_text(
                encoding="utf-8"
            )

            daten = json.loads(json_inhalt)

            studentendaten = daten["student"]
            studiengangsdaten = daten["studiengang"]
            belegungsdaten = daten["belegungen"]

            # 1. Module rekonstruieren

            moduldaten = studiengangsdaten["module"]

            if not isinstance(moduldaten, list):
                raise ValueError(
                    "Die Module müssen als Liste vorliegen."
                )

            module = [
                Modul(
                    modul_kuerzel=eintrag["modul_kuerzel"],
                    bezeichnung=eintrag["bezeichnung"],
                    ects=eintrag["ects"]
                )
                for eintrag in moduldaten
            ]

            # 2. Studiengang rekonstruieren

            studiengang = Studiengang(
                studiengang_kuerzel=(
                    studiengangsdaten["studiengang_kuerzel"]
                ),
                bezeichnung=studiengangsdaten["bezeichnung"],
                module=module
            )

            # 3. Student rekonstruieren

            zielnote = studentendaten["zielnote"]

            if not isinstance(zielnote, str):
                raise ValueError(
                    "Die Zielnote muss als Zeichenkette vorliegen."
                )

            student = Student(
                matrikelnummer=studentendaten["matrikelnummer"],
                studienbeginn=date.fromisoformat(
                    studentendaten["studienbeginn"]
                ),
                geplante_studiendauer_monate=(
                    studentendaten["geplante_studiendauer_monate"]
                ),
                zielnote=Decimal(zielnote),
                studiengang=studiengang
            )

            # 4. Modulreferenzen vorbereiten

            module_nach_kuerzel = {
                modul.modul_kuerzel: modul
                for modul in studiengang.module
            }

            # 5. Belegungen und Prüfungsleistungen rekonstruieren

            if not isinstance(belegungsdaten, list):
                raise ValueError(
                    "Die Belegungen müssen als Liste vorliegen."
                )

            for eintrag in belegungsdaten:
                modul_kuerzel = eintrag["modul_kuerzel"]

                if modul_kuerzel not in module_nach_kuerzel:
                    raise ValueError(
                        f"Unbekanntes Modul: {modul_kuerzel}"
                    )

                modul = module_nach_kuerzel[modul_kuerzel]

                status = Bearbeitungsstatus(
                    eintrag["bearbeitungsstatus"]
                )

                pruefungsdaten = eintrag["pruefungsleistung"]

                if status == Bearbeitungsstatus.ABGESCHLOSSEN:
                    if not isinstance(pruefungsdaten, dict):
                        raise ValueError(
                            "Eine abgeschlossene Belegung benötigt "
                            "eine Prüfungsleistung."
                        )

                elif pruefungsdaten is not None:
                    raise ValueError(
                        "Eine nicht abgeschlossene Belegung darf "
                        "keine Prüfungsleistung enthalten."
                    )

                belegung = student.belege_modul(modul)

                if status in (
                    Bearbeitungsstatus.IN_BEARBEITUNG,
                    Bearbeitungsstatus.ABGESCHLOSSEN
                ):
                    belegung.beginne_bearbeitung()

                if status == Bearbeitungsstatus.ABGESCHLOSSEN:
                    note = pruefungsdaten["note"]

                    if note is not None and not isinstance(note, str):
                        raise ValueError(
                            "Die Note muss als Zeichenkette oder "
                            "null vorliegen."
                        )

                    belegung.schliesse_ab(
                        datum=date.fromisoformat(
                            pruefungsdaten["abschlussdatum"]
                        ),
                        note=Decimal(note) if note is not None else None
                    )

            return student

        except (
            KeyError,
            TypeError,
            ValueError,
            InvalidOperation
        ) as fehler:
            raise ValueError(
                f"Ungültige Studiendaten in '{dateipfad}': {fehler}"
            ) from fehler
