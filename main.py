
"""Einstiegspunkt der Studiendashboard-Anwendung."""

import sys
from tkinter import TclError

from application import Application


def main(dateipfad: str | None = None) -> int:
    """Startet die Anwendung und behandelt Startfehler."""

    try:

        application = Application(dateipfad)
        application.run()

    except FileNotFoundError as fehler:

        print(
            f"Die Studiendatei wurde nicht gefunden:\n{fehler}",
            file=sys.stderr
        )

        return 1

    except ValueError as fehler:

        print(
            f"Die Studiendaten sind ungültig:\n{fehler}",
            file=sys.stderr
        )

        return 1

    except OSError as fehler:

        print(
            f"Fehler beim Zugriff auf die Studiendatei:\n{fehler}",
            file=sys.stderr
        )

        return 1

    except TclError as fehler:

        print(
            f"Die grafische Oberfläche konnte nicht "
            f"gestartet werden:\n{fehler}",
            file=sys.stderr
        )

        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
