
"""Automatisierte Tests des JsonRepository und der Datenpersistenz."""

import json
import unittest
from datetime import date
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory

from domain.bearbeitungsstatus import Bearbeitungsstatus
from domain.modul import Modul
from domain.studiengang import Studiengang
from domain.student import Student
from repository.json_repository import JsonRepository
from service.studienfortschritt_service import StudienfortschrittService


class TestJsonRepository(unittest.TestCase):
    """Prüft die Speicherung und Rekonstruktion des Studienmodells."""

    def setUp(self) -> None:
        """Erstellt ein unabhängiges Studienmodell und eine temporäre Datei."""

        self.temp_ordner = TemporaryDirectory()
        self.addCleanup(self.temp_ordner.cleanup)

        self.dateipfad = (
            Path(self.temp_ordner.name) / "studiendaten.json"
        )

        self.repository = JsonRepository(str(self.dateipfad))
        self.service = StudienfortschrittService()
        self.stand = date(2026, 7, 1)

        self.modul1 = Modul("M01", "Python", 5)
        self.modul2 = Modul("M02", "Java", 10)
        self.modul3 = Modul("M03", "Projekt", 5)
        self.modul4 = Modul("M04", "Datenbanken", 10)
        self.modul5 = Modul("M05", "Softwarearchitektur", 5)
        self.modul6 = Modul("M06", "DevOps", 5)

        self.studiengang = Studiengang(
            "SE",
            "Softwareentwicklung",
            [
                self.modul1,
                self.modul2,
                self.modul3,
                self.modul4,
                self.modul5,
                self.modul6
            ]
        )

        self.student = Student(
            "TEST001",
            date(2025, 1, 1),
            36,
            Decimal("2.0"),
            self.studiengang
        )

        self._erstelle_beispielbelegungen()

    def _schliesse_modul_ab(
        self,
        modul: Modul,
        note: Decimal | None
    ) -> None:
        """Erstellt und beendet eine Modulbelegung."""

        belegung = self.student.belege_modul(modul)
        belegung.beginne_bearbeitung()
        belegung.schliesse_ab(date(2026, 6, 1), note)

    def _erstelle_beispielbelegungen(self) -> None:
        """Erstellt Belegungen mit unterschiedlichen Bearbeitungsstatus."""

        self._schliesse_modul_ab(
            self.modul1, Decimal("1.7")
        )
        self._schliesse_modul_ab(
            self.modul2, Decimal("2.6")
        )
        self._schliesse_modul_ab(self.modul3, None)

        belegung = self.student.belege_modul(self.modul4)
        belegung.beginne_bearbeitung()

        self.student.belege_modul(self.modul5)

        # Modul 6 besitzt bewusst keine Belegung.

    def _lies_json_daten(self) -> dict:
        """Speichert das Studienmodell und liest die JSON-Daten."""

        self.repository.speichere_studienmodell(self.student)

        return json.loads(
            self.dateipfad.read_text(encoding="utf-8")
        )

    def _schreibe_json_daten(self, daten: dict) -> None:
        """Schreibt gezielt veränderte JSON-Daten für Negativtests."""

        self.dateipfad.write_text(
            json.dumps(
                daten,
                ensure_ascii=False,
                indent=4
            ),
            encoding="utf-8"
        )

    # Speicherung und Rekonstruktion

    def test_serialisierung(self) -> None:
        daten = self._lies_json_daten()

        self.assertTrue(self.dateipfad.exists())

        self.assertEqual(
            set(daten.keys()),
            {"student", "studiengang", "belegungen"}
        )

        self.assertEqual(
            daten["student"]["matrikelnummer"], "TEST001"
        )
        self.assertEqual(
            daten["student"]["studienbeginn"], "2025-01-01"
        )
        self.assertEqual(
            daten["student"]["zielnote"], "2.0"
        )

        self.assertEqual(
            len(daten["studiengang"]["module"]), 6
        )
        self.assertEqual(len(daten["belegungen"]), 5)

        self.assertEqual(
            daten["belegungen"][0]["bearbeitungsstatus"],
            "ABGESCHLOSSEN"
        )

        self.assertEqual(
            daten["belegungen"][0]["pruefungsleistung"],
            {
                "abschlussdatum": "2026-06-01",
                "note": "1.7"
            }
        )

        self.assertIsNone(
            daten["belegungen"][2]["pruefungsleistung"]["note"]
        )

        self.assertIsNone(
            daten["belegungen"][3]["pruefungsleistung"]
        )

        self.assertNotIn(
            "gesamt_ects", daten["studiengang"]
        )

    def test_round_trip(self) -> None:
        self.repository.speichere_studienmodell(self.student)

        geladen = self.repository.lade_studienmodell()

        self.assertIsInstance(geladen, Student)
        self.assertIsNot(geladen, self.student)

        self.assertEqual(
            geladen.matrikelnummer,
            self.student.matrikelnummer
        )
        self.assertEqual(
            geladen.studienbeginn,
            self.student.studienbeginn
        )
        self.assertEqual(
            geladen.studiengang.studiengang_kuerzel,
            self.studiengang.studiengang_kuerzel
        )
        self.assertEqual(
            geladen.studiengang.bezeichnung,
            self.studiengang.bezeichnung
        )

        alte_werte = self.service.erstelle_dashboard_werte(
            self.student, self.stand
        )
        neue_werte = self.service.erstelle_dashboard_werte(
            geladen, self.stand
        )

        self.assertEqual(alte_werte, neue_werte)

        alte_zeilen = self.service.erstelle_modulzeilen(
            self.student
        )
        neue_zeilen = self.service.erstelle_modulzeilen(
            geladen
        )

        self.assertEqual(alte_zeilen, neue_zeilen)

        self.assertEqual(
            len(geladen.studiengang.module), 6
        )
        self.assertEqual(len(geladen.belegungen), 5)

        self.assertIsInstance(geladen.zielnote, Decimal)
        self.assertIsInstance(geladen.studienbeginn, date)

        module_nach_kuerzel = {
            modul.modul_kuerzel: modul
            for modul in geladen.studiengang.module
        }

        for belegung in geladen.belegungen:
            self.assertIs(
                belegung.modul,
                module_nach_kuerzel[belegung.modul.modul_kuerzel]
            )

        for original, rekonstruiert in zip(
            self.student.belegungen,
            geladen.belegungen
        ):
            self.assertIs(
                original.bearbeitungsstatus,
                rekonstruiert.bearbeitungsstatus
            )

            if original.pruefungsleistung is None:
                self.assertIsNone(
                    rekonstruiert.pruefungsleistung
                )
            else:
                leistung = rekonstruiert.pruefungsleistung
                self.assertIsNotNone(leistung)

                self.assertEqual(
                    original.pruefungsleistung.abschlussdatum,
                    leistung.abschlussdatum
                )
                self.assertEqual(
                    original.pruefungsleistung.note,
                    leistung.note
                )

        self.assertIs(
            geladen.belegungen[4].bearbeitungsstatus,
            Bearbeitungsstatus.OFFEN
        )

        self.assertNotIn(
            "M06",
            [
                belegung.modul.modul_kuerzel
                for belegung in geladen.belegungen
            ]
        )

    def test_studienmodell_ohne_belegungen(self) -> None:
        student = Student(
            "TEST002",
            date(2025, 1, 1),
            36,
            Decimal("2.0"),
            self.studiengang
        )

        self.repository.speichere_studienmodell(student)

        geladen = self.repository.lade_studienmodell()

        self.assertEqual(len(geladen.belegungen), 0)
        self.assertEqual(geladen.berechne_erreichte_ects(), 0)
        self.assertIsNone(
            geladen.berechne_notendurchschnitt()
        )
        self.assertEqual(
            geladen.studiengang.gesamt_ects, 40
        )

    def test_aktualisierte_daten_speichern(self) -> None:
        self.repository.speichere_studienmodell(self.student)

        self.student.zielnote = Decimal("1.7")
        self.student.geplante_studiendauer_monate = 48

        self.repository.speichere_studienmodell(self.student)

        geladen = self.repository.lade_studienmodell()

        self.assertEqual(
            geladen.zielnote, Decimal("1.7")
        )
        self.assertEqual(
            geladen.geplante_studiendauer_monate, 48
        )
        self.assertEqual(
            geladen.berechne_erreichte_ects(), 20
        )

    # Fehlerbehandlung

    def test_fehlende_datei(self) -> None:
        self.assertFalse(self.dateipfad.exists())

        with self.assertRaises(FileNotFoundError):
            self.repository.lade_studienmodell()

    def test_ungueltige_json_syntax(self) -> None:
        self.dateipfad.write_text(
            '{"student": ',
            encoding="utf-8"
        )

        with self.assertRaises(ValueError):
            self.repository.lade_studienmodell()

    def test_fehlendes_pflichtattribut(self) -> None:
        daten = self._lies_json_daten()

        del daten["student"]["matrikelnummer"]

        self._schreibe_json_daten(daten)

        with self.assertRaises(ValueError):
            self.repository.lade_studienmodell()

    def test_unbekanntes_modul(self) -> None:
        daten = self._lies_json_daten()

        daten["belegungen"][0]["modul_kuerzel"] = "M99"

        self._schreibe_json_daten(daten)

        with self.assertRaises(ValueError):
            self.repository.lade_studienmodell()

    def test_doppelte_belegung(self) -> None:
        daten = self._lies_json_daten()

        daten["belegungen"].append(
            daten["belegungen"][0].copy()
        )

        self._schreibe_json_daten(daten)

        with self.assertRaises(ValueError):
            self.repository.lade_studienmodell()

    def test_ungueltiger_bearbeitungsstatus(self) -> None:
        daten = self._lies_json_daten()

        daten["belegungen"][0]["bearbeitungsstatus"] = (
            "UNBEKANNT"
        )

        self._schreibe_json_daten(daten)

        with self.assertRaises(ValueError):
            self.repository.lade_studienmodell()

    def test_abschluss_ohne_pruefungsleistung(self) -> None:
        daten = self._lies_json_daten()

        daten["belegungen"][0]["pruefungsleistung"] = None

        self._schreibe_json_daten(daten)

        with self.assertRaises(ValueError):
            self.repository.lade_studienmodell()

    def test_pruefungsleistung_bei_offener_belegung(self) -> None:
        for status in ["OFFEN", "IN_BEARBEITUNG"]:
            with self.subTest(status=status):
                daten = self._lies_json_daten()

                daten["belegungen"][0]["bearbeitungsstatus"] = (
                    status
                )

                self._schreibe_json_daten(daten)

                with self.assertRaises(ValueError):
                    self.repository.lade_studienmodell()

    def test_ungueltige_note(self) -> None:
        for note in ["5.0", "0.5", "NaN", "abc", 2.3]:
            with self.subTest(note=note):
                daten = self._lies_json_daten()

                daten["belegungen"][0]["pruefungsleistung"]["note"] = (
                    note
                )

                self._schreibe_json_daten(daten)

                with self.assertRaises(ValueError):
                    self.repository.lade_studienmodell()

    def test_ungueltiges_abschlussdatum(self) -> None:
        daten = self._lies_json_daten()

        daten["belegungen"][0]["pruefungsleistung"]["abschlussdatum"] = (
            "2026-02-30"
        )

        self._schreibe_json_daten(daten)

        with self.assertRaises(ValueError):
            self.repository.lade_studienmodell()

    def test_ungueltige_datenstruktur(self) -> None:
        daten = self._lies_json_daten()
        daten["studiengang"]["module"] = {}

        self._schreibe_json_daten(daten)

        with self.assertRaises(ValueError):
            self.repository.lade_studienmodell()

        daten = self._lies_json_daten()
        daten["belegungen"] = {}

        self._schreibe_json_daten(daten)

        with self.assertRaises(ValueError):
            self.repository.lade_studienmodell()


if __name__ == "__main__":
    unittest.main()
