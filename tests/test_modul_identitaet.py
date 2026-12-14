
"""Regressionstests zur Kapselung der fachlichen Modulidentität."""

import unittest

from domain.modul import Modul
from domain.studiengang import Studiengang


class TestModulIdentitaet(unittest.TestCase):
    """Prüft den Schutz des fachlichen Modulkuerzels."""

    def test_modul_kuerzel_schreibgeschuetzt(self) -> None:
        """Verhindert die nachträgliche Änderung des Modulkuerzels."""

        modul = Modul(" M01 ", "Python", 5)

        self.assertEqual(modul.modul_kuerzel, "M01")

        with self.assertRaises(AttributeError):
            modul.modul_kuerzel = "M03"

        self.assertEqual(modul.modul_kuerzel, "M01")

    def test_eindeutigkeit_der_modulkuerzel_bleibt_erhalten(self) -> None:
        """Verhindert doppelte Modulkuerzel durch nachträgliche Änderung."""

        modul1 = Modul("M01", "Python", 5)
        modul2 = Modul("M02", "Java", 10)

        studiengang = Studiengang(
            "SE",
            "Softwareentwicklung",
            [modul1, modul2]
        )

        with self.assertRaises(AttributeError):
            modul2.modul_kuerzel = "M01"

        self.assertEqual(
            [modul.modul_kuerzel for modul in studiengang.module],
            ["M01", "M02"]
        )

        with self.assertRaises(ValueError):
            studiengang.fuege_modul_hinzu(
                Modul("M01", "Anderes Modul", 5)
            )

        self.assertEqual(len(studiengang.module), 2)


if __name__ == "__main__":
    unittest.main()
