
"""Automatisierte Tests der Klasse Studiengang und ihrer Modulassoziation."""

import unittest

from domain.modul import Modul
from domain.studiengang import Studiengang


class TestStudiengang(unittest.TestCase):
    """Prüft die Stammdaten, Modulverwaltung und abgeleiteten Eigenschaften."""

    def setUp(self) -> None:
        """Erstellt eine gemeinsame Ausgangssituation für jeden Test."""

        self.modul1 = Modul("M01", "Python", 5)
        self.modul2 = Modul("M02", "Java", 10)

        self.studiengang = Studiengang(
            "SE",
            "Softwareentwicklung",
            [self.modul1, self.modul2]
        )

    def test_gueltiger_studiengang(self) -> None:
        self.assertEqual(
            self.studiengang.studiengang_kuerzel, "SE"
        )
        self.assertEqual(
            self.studiengang.bezeichnung, "Softwareentwicklung"
        )
        self.assertEqual(len(self.studiengang.module), 2)
        self.assertEqual(self.studiengang.gesamt_ects, 15)

    def test_ungueltige_stammdaten(self) -> None:
        with self.assertRaises(ValueError):
            Studiengang("", "Softwareentwicklung", [self.modul1])

        with self.assertRaises(ValueError):
            Studiengang("SE", "   ", [self.modul1])

    def test_studiengang_ohne_module(self) -> None:
        with self.assertRaises(ValueError):
            Studiengang("SE", "Softwareentwicklung", [])

    def test_doppelte_module_bei_initialisierung(self) -> None:
        with self.assertRaises(ValueError):
            Studiengang(
                "SE",
                "Softwareentwicklung",
                [
                    self.modul1,
                    Modul("M01", "Anderes Modul", 5)
                ]
            )

    def test_modul_hinzufuegen(self) -> None:
        neues_modul = Modul("M03", "Datenbanken", 5)

        self.studiengang.fuege_modul_hinzu(neues_modul)

        self.assertIn(neues_modul, self.studiengang.module)
        self.assertEqual(len(self.studiengang.module), 3)
        self.assertEqual(self.studiengang.gesamt_ects, 20)

    def test_doppeltes_modul_hinzufuegen(self) -> None:
        with self.assertRaises(ValueError):
            self.studiengang.fuege_modul_hinzu(
                Modul("M01", "Anderes Modul", 5)
            )

        self.assertEqual(len(self.studiengang.module), 2)
        self.assertEqual(self.studiengang.gesamt_ects, 15)

    def test_ungueltiges_modul_hinzufuegen(self) -> None:
        with self.assertRaises(ValueError):
            self.studiengang.fuege_modul_hinzu("Kein Modul")

        self.assertEqual(len(self.studiengang.module), 2)

    def test_automatische_ects_neuberechnung(self) -> None:
        self.assertEqual(self.studiengang.gesamt_ects, 15)

        self.modul1.ects = 10

        self.assertEqual(self.studiengang.gesamt_ects, 20)

    def test_gesamt_ects_schreibgeschuetzt(self) -> None:
        with self.assertRaises(AttributeError):
            self.studiengang.gesamt_ects = 180

        self.assertEqual(self.studiengang.gesamt_ects, 15)

    def test_modulsammlung_gekapselt(self) -> None:
        self.assertIsInstance(self.studiengang.module, tuple)

        with self.assertRaises(AttributeError):
            self.studiengang.module.append(
                Modul("M03", "Datenbanken", 5)
            )

        self.assertEqual(len(self.studiengang.module), 2)

    def test_unabhaengigkeit_von_urspruenglicher_liste(self) -> None:
        module = [self.modul1]

        studiengang = Studiengang(
            "SE",
            "Softwareentwicklung",
            module
        )

        module.append(self.modul2)

        self.assertEqual(len(studiengang.module), 1)
        self.assertEqual(studiengang.gesamt_ects, 5)


if __name__ == "__main__":
    unittest.main()
