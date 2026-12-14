
"""Stellt die grafische Benutzeroberfläche des Studiendashboards bereit."""

import tkinter as tk
from tkinter import ttk

from domain.bearbeitungsstatus import Bearbeitungsstatus
from dto.dashboard_kennzahlen_dto import DashboardKennzahlenDTO
from dto.modul_dto import ModulDTO


class DashboardView:
    """Visualisiert den individuellen Studienfortschritt."""

    def __init__(self) -> None:
        """Initialisiert das Hauptfenster der Anwendung."""
        self._fenster = tk.Tk()
        self._fenster.title("Studiendashboard")
        self._fenster.geometry("1100x800")
        self._fenster.minsize(850, 700)
        self._oberflaeche_erstellt = False

    def erstelle_oberflaeche(self) -> None:
        """Erstellt die grundlegende Struktur der Benutzeroberfläche."""
        if self._oberflaeche_erstellt:
            return

        self._konfiguriere_stile()
        self._fenster.columnconfigure(0, weight=1)
        self._fenster.rowconfigure(0, weight=1)
        self._hauptbereich = ttk.Frame(self._fenster, padding=12)
        self._hauptbereich.grid(row=0, column=0, sticky="nsew")
        self._hauptbereich.columnconfigure(0, weight=1)
        self._hauptbereich.rowconfigure(3, weight=1)

        self._kopfbereich = ttk.Frame(self._hauptbereich)
        self._kopfbereich.grid(
            row=0, column=0, sticky="ew", pady=(0, 10)
        )

        ttk.Label(
            self._kopfbereich,
            text="Studiendashboard",
            style="Titel.TLabel"
        ).pack(anchor="w")

        ttk.Label(
            self._kopfbereich,
            text="Übersicht des individuellen Studienfortschritts",
            font=("Segoe UI", 11)
        ).pack(anchor="w", pady=(3, 0))

        # Bereich für die Dashboard-Kennzahlen

        self._kennzahlenbereich = ttk.LabelFrame(
            self._hauptbereich,
            text="Studienkennzahlen",
            padding=8
        )

        self._kennzahlenbereich.grid(
            row=1, column=0, sticky="ew", pady=(0, 10)
        )

        self._erstelle_kennzahlenbereich()

        # Bereich für den SOLL-IST-Vergleich

        self._soll_ist_bereich = ttk.LabelFrame(
            self._hauptbereich,
            text="SOLL-IST-Vergleich",
            padding=8
        )

        self._soll_ist_bereich.grid(
            row=2, column=0, sticky="ew", pady=(0, 10)
        )

        self._erstelle_soll_ist_bereich()

        # Bereich für die Modulübersicht

        self._modulbereich = ttk.LabelFrame(
            self._hauptbereich,
            text="Modulübersicht",
            padding=8
        )

        self._modulbereich.grid(
            row=3, column=0, sticky="nsew"
        )

        self._erstelle_modulbereich()

        self._oberflaeche_erstellt = True

    def _konfiguriere_stile(self) -> None:
        """Definiert die visuellen Stile der Benutzeroberfläche."""

        stil = ttk.Style(self._fenster)
        stil.theme_use("clam")

        hintergrund = "#F0F3F8"

        self._fenster.configure(background=hintergrund)

        stil.configure(
            "TFrame",
            background=hintergrund
        )

        stil.configure(
            "TLabel",
            background=hintergrund,
            foreground="#203751",
            font=("Segoe UI", 10)
        )

        stil.configure(
            "TLabelframe",
            background=hintergrund,
            bordercolor="#C4CEDB"
        )

        stil.configure(
            "TLabelframe.Label",
            background=hintergrund,
            foreground="#203751",
            font=("Segoe UI", 11, "bold")
        )

        stil.configure(
            "Titel.TLabel",
            font=("Segoe UI", 24, "bold"),
            foreground="#203751"
        )

        stil.configure(
            "KennzahlTitel.TLabel",
            font=("Segoe UI", 11, "bold"),
            foreground="#526579",
            background="#FFFFFF"
        )

        stil.configure(
            "KennzahlWert.TLabel",
            font=("Segoe UI", 22, "bold"),
            foreground="#25466E",
            background="#FFFFFF"
        )

        stil.configure(
            "KennzahlText.TLabel",
            font=("Segoe UI", 10),
            foreground="#526579",
            background="#FFFFFF"
        )

        stil.configure(
            "Erfolg.TLabel",
            foreground="#27865A",
            background="#FFFFFF",
            font=("Segoe UI", 10)
        )

        stil.configure(
            "Warnung.TLabel",
            foreground="#94651D",
            background="#FFFFFF",
            font=("Segoe UI", 10)
        )

        stil.configure(
            "Kennzahl.TFrame",
            background="#FFFFFF"
        )

        stil.configure(
            "Dashboard.Horizontal.TProgressbar",
            background="#527EAA",
            troughcolor="#E7ECF3",
            thickness=12
        )

        stil.configure(
            "Soll.Horizontal.TProgressbar",
            background="#95A9C3",
            troughcolor="#E7ECF3",
            thickness=12
        )

        stil.configure(
            "AbweichungPositiv.TLabel",
            foreground="#27865A",
            font=("Segoe UI", 11, "bold")
        )

        stil.configure(
            "AbweichungNegativ.TLabel",
            foreground="#B94B4B",
            font=("Segoe UI", 11, "bold")
        )

        stil.configure(
            "AbweichungNeutral.TLabel",
            foreground="#526579",
            font=("Segoe UI", 11, "bold")
        )

        # Stile für die Modulübersicht und die Tabelle

        for name, farbe in (
            ("Abgeschlossen", "#27865A"),
            ("InBearbeitung", "#94651D"),
            ("Offen", "#526579")
        ):
            stil.configure(
                f"{name}.TLabel",
                foreground=farbe,
                background="#FFFFFF",
                font=("Segoe UI", 17, "bold")
            )

        stil.configure(
            "Dashboard.Treeview",
            font=("Segoe UI", 10),
            rowheight=27,
            background="#FFFFFF",
            fieldbackground="#FFFFFF",
            foreground="#203751"
        )

        stil.configure(
            "Dashboard.Treeview.Heading",
            font=("Segoe UI", 10, "bold"),
            background="#E2E9F2",
            foreground="#203751"
        )

        stil.map(
            "Dashboard.Treeview",
            background=[("selected", "#527EAA")],
            foreground=[("selected", "#FFFFFF")]
        )

    def _erstelle_kennzahlenbereich(self) -> None:
        """Erstellt die drei zentralen Kennzahlenkarten."""

        for spalte in range(3):
            self._kennzahlenbereich.columnconfigure(
                spalte,
                weight=1,
                uniform="kennzahlen"
            )

        self._kennzahlenbereich.rowconfigure(0, weight=1)

        # Karte 1: Studiendauer

        dauer_karte = ttk.Frame(
            self._kennzahlenbereich,
            style="Kennzahl.TFrame",
            padding=10
        )

        dauer_karte.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(0, 6)
        )

        ttk.Label(
            dauer_karte,
            text="Studiendauer",
            style="KennzahlTitel.TLabel"
        ).pack(anchor="w")

        self._dauer_wert = ttk.Label(
            dauer_karte,
            text="– / –",
            style="KennzahlWert.TLabel"
        )

        self._dauer_wert.pack(anchor="w", pady=(3, 0))

        ttk.Label(
            dauer_karte,
            text="Monate",
            style="KennzahlText.TLabel"
        ).pack(anchor="w")

        self._dauer_fortschritt = ttk.Progressbar(
            dauer_karte,
            orient="horizontal",
            mode="determinate",
            style="Dashboard.Horizontal.TProgressbar"
        )

        self._dauer_fortschritt.pack(
            fill="x",
            pady=(5, 3)
        )

        self._dauer_rest = ttk.Label(
            dauer_karte,
            text="– Monate verbleibend",
            style="KennzahlText.TLabel"
        )

        self._dauer_rest.pack(anchor="w")

        # Karte 2: Notendurchschnitt

        note_karte = ttk.Frame(
            self._kennzahlenbereich,
            style="Kennzahl.TFrame",
            padding=10
        )

        note_karte.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=3
        )

        ttk.Label(
            note_karte,
            text="Notendurchschnitt",
            style="KennzahlTitel.TLabel"
        ).pack(anchor="w")

        self._note_wert = ttk.Label(
            note_karte,
            text="–",
            style="KennzahlWert.TLabel"
        )

        self._note_wert.pack(anchor="w", pady=(3, 0))

        self._note_ziel = ttk.Label(
            note_karte,
            text="Zielnote: –",
            style="KennzahlText.TLabel"
        )

        self._note_ziel.pack(anchor="w")

        self._note_status = ttk.Label(
            note_karte,
            text="Noch keine Bewertung",
            style="KennzahlText.TLabel"
        )

        self._note_status.pack(
            anchor="w",
            pady=(10, 0)
        )

        # Karte 3: Studienfortschritt

        fortschritt_karte = ttk.Frame(
            self._kennzahlenbereich,
            style="Kennzahl.TFrame",
            padding=10
        )

        fortschritt_karte.grid(
            row=0,
            column=2,
            sticky="nsew",
            padx=(6, 0)
        )

        ttk.Label(
            fortschritt_karte,
            text="Studienfortschritt",
            style="KennzahlTitel.TLabel"
        ).pack(anchor="w")

        self._fortschritt_wert = ttk.Label(
            fortschritt_karte,
            text="– %",
            style="KennzahlWert.TLabel"
        )

        self._fortschritt_wert.pack(
            anchor="w",
            pady=(3, 0)
        )

        self._ects_wert = ttk.Label(
            fortschritt_karte,
            text="– / – ECTS",
            style="KennzahlText.TLabel"
        )

        self._ects_wert.pack(anchor="w")

        self._ects_fortschritt = ttk.Progressbar(
            fortschritt_karte,
            orient="horizontal",
            mode="determinate",
            maximum=100,
            style="Dashboard.Horizontal.TProgressbar"
        )

        self._ects_fortschritt.pack(
            fill="x",
            pady=(5, 3)
        )

        self._ects_rest = ttk.Label(
            fortschritt_karte,
            text="– ECTS verbleibend",
            style="KennzahlText.TLabel"
        )

        self._ects_rest.pack(anchor="w")

    def _erstelle_soll_ist_bereich(self) -> None:
        """Erstellt die Komponenten für den SOLL-IST-Vergleich."""

        self._soll_ist_bereich.columnconfigure(1, weight=1)

        # SOLL: Geplante ECTS

        ttk.Label(
            self._soll_ist_bereich,
            text="SOLL",
            font=("Segoe UI", 11, "bold")
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=(0, 15),
            pady=3
        )

        self._soll_fortschritt = ttk.Progressbar(
            self._soll_ist_bereich,
            orient="horizontal",
            mode="determinate",
            style="Soll.Horizontal.TProgressbar"
        )

        self._soll_fortschritt.grid(
            row=0,
            column=1,
            sticky="ew",
            pady=3
        )

        self._soll_wert = ttk.Label(
            self._soll_ist_bereich,
            text="– ECTS",
            width=16,
            anchor="e"
        )

        self._soll_wert.grid(
            row=0,
            column=2,
            padx=(15, 0)
        )

        # IST: Tatsächlich erreichte ECTS

        ttk.Label(
            self._soll_ist_bereich,
            text="IST",
            font=("Segoe UI", 11, "bold")
        ).grid(
            row=1,
            column=0,
            sticky="w",
            padx=(0, 15),
            pady=3
        )

        self._ist_fortschritt = ttk.Progressbar(
            self._soll_ist_bereich,
            orient="horizontal",
            mode="determinate",
            style="Dashboard.Horizontal.TProgressbar"
        )

        self._ist_fortschritt.grid(
            row=1,
            column=1,
            sticky="ew",
            pady=3
        )

        self._ist_wert = ttk.Label(
            self._soll_ist_bereich,
            text="– ECTS",
            width=16,
            anchor="e"
        )

        self._ist_wert.grid(
            row=1,
            column=2,
            padx=(15, 0)
        )

        # ECTS-Abweichung

        ttk.Label(
            self._soll_ist_bereich,
            text="ECTS-Abweichung:",
            font=("Segoe UI", 10)
        ).grid(
            row=2,
            column=0,
            columnspan=2,
            sticky="w",
            pady=(5, 0)
        )

        self._abweichung_wert = ttk.Label(
            self._soll_ist_bereich,
            text="–",
            style="AbweichungNeutral.TLabel"
        )

        self._abweichung_wert.grid(
            row=2,
            column=1,
            columnspan=2,
            sticky="e",
            pady=(5, 0)
        )

    def _erstelle_modulbereich(self) -> None:
        """Erstellt die Statusübersicht und die scrollbare Modultabelle."""

        self._modulbereich.columnconfigure(0, weight=1)
        self._modulbereich.rowconfigure(1, weight=1)

        # Übersicht der Bearbeitungsstatus

        statusbereich = ttk.Frame(self._modulbereich)

        statusbereich.grid(
            row=0,
            column=0,
            sticky="ew",
            pady=(0, 8)
        )

        statusfelder = []

        for spalte, (titel, stil) in enumerate((
            ("Abgeschlossen", "Abgeschlossen.TLabel"),
            ("In Bearbeitung", "InBearbeitung.TLabel"),
            ("Offen", "Offen.TLabel")
        )):

            statusbereich.columnconfigure(
                spalte,
                weight=1,
                uniform="modulstatus"
            )

            karte = ttk.Frame(
                statusbereich,
                style="Kennzahl.TFrame",
                padding=6
            )

            karte.grid(
                row=0,
                column=spalte,
                sticky="nsew",
                padx=3
            )

            ttk.Label(
                karte,
                text=titel,
                style="KennzahlTitel.TLabel"
            ).pack(
                side="left",
                padx=(4, 8)
            )

            wert = ttk.Label(
                karte,
                text="–",
                style=stil
            )

            wert.pack(
                side="right",
                padx=(8, 4)
            )

            statusfelder.append(wert)

        (
            self._module_abgeschlossen_wert,
            self._module_in_bearbeitung_wert,
            self._module_offen_wert
        ) = statusfelder

        # Container für die Modultabelle

        tabellenbereich = ttk.Frame(self._modulbereich)

        tabellenbereich.grid(
            row=1,
            column=0,
            sticky="nsew"
        )

        tabellenbereich.columnconfigure(0, weight=1)
        tabellenbereich.rowconfigure(0, weight=1)

        spalten = (
            "kuerzel",
            "modul",
            "ects",
            "status",
            "note"
        )

        self._modultabelle = ttk.Treeview(
            tabellenbereich,
            columns=spalten,
            show="headings",
            height=6,
            style="Dashboard.Treeview",
            selectmode="browse"
        )

        self._modultabelle.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        # Spalten konfigurieren

        for spalte, titel, breite, mindestbreite, ausrichtung in (
            ("kuerzel", "Kürzel", 75, 65, "center"),
            ("modul", "Modul", 470, 380, "w"),
            ("ects", "ECTS", 65, 55, "center"),
            ("status", "Status", 155, 140, "center"),
            ("note", "Note", 75, 60, "center")
        ):

            self._modultabelle.heading(
                spalte,
                text=titel,
                anchor=ausrichtung
            )

            self._modultabelle.column(
                spalte,
                width=breite,
                minwidth=mindestbreite,
                anchor=ausrichtung,
                stretch=(spalte == "modul")
            )

        # Farbige Darstellung der Modulstatus

        self._modultabelle.tag_configure(
            "abgeschlossen",
            foreground="#226B47",
            background="#EFF8F2"
        )

        self._modultabelle.tag_configure(
            "in_bearbeitung",
            foreground="#805615",
            background="#FFF7E6"
        )

        self._modultabelle.tag_configure(
            "offen",
            foreground="#526579",
            background="#FFFFFF"
        )

        # Vertikale Scrollbar

        vertikal = ttk.Scrollbar(
            tabellenbereich,
            orient="vertical",
            command=self._modultabelle.yview
        )

        vertikal.grid(
            row=0,
            column=1,
            sticky="ns"
        )

        # Horizontale Scrollbar

        horizontal = ttk.Scrollbar(
            tabellenbereich,
            orient="horizontal",
            command=self._modultabelle.xview
        )

        horizontal.grid(
            row=1,
            column=0,
            sticky="ew"
        )

        self._modultabelle.configure(
            yscrollcommand=vertikal.set,
            xscrollcommand=horizontal.set
        )

        # Anzahl der dargestellten Module

        self._modulanzahl = ttk.Label(
            self._modulbereich,
            text="0 Module insgesamt"
        )

        self._modulanzahl.grid(
            row=2,
            column=0,
            sticky="w",
            pady=(5, 0)
        )

    def zeige_kennzahlen(
        self,
        werte: DashboardKennzahlenDTO
    ) -> None:
        """Visualisiert die übergebenen Studienkennzahlen."""

        self.erstelle_oberflaeche()

        # Studiendauer

        self._dauer_wert.configure(
            text=(
                f"{werte.vergangene_monate} / "
                f"{werte.geplante_studiendauer_monate}"
            )
        )

        self._dauer_rest.configure(
            text=f"{werte.verbleibende_monate} Monate verbleibend"
        )

        self._dauer_fortschritt.configure(
            maximum=werte.geplante_studiendauer_monate,
            value=min(
                werte.vergangene_monate,
                werte.geplante_studiendauer_monate
            )
        )

        # Notendurchschnitt

        zielnote = f"{werte.zielnote:.2f}".replace(".", ",")

        self._note_ziel.configure(
            text=f"Zielnote: {zielnote}"
        )

        if werte.notendurchschnitt is None:

            self._note_wert.configure(text="–")

            self._note_status.configure(
                text="Noch keine Bewertung",
                style="KennzahlText.TLabel"
            )

        else:

            notendurchschnitt = (
                f"{werte.notendurchschnitt:.2f}"
                .replace(".", ",")
            )

            self._note_wert.configure(
                text=notendurchschnitt
            )

            if werte.notendurchschnitt <= werte.zielnote:

                self._note_status.configure(
                    text="Ziel erreicht",
                    style="Erfolg.TLabel"
                )

            else:

                self._note_status.configure(
                    text="Ziel noch nicht erreicht",
                    style="Warnung.TLabel"
                )

        # Studienfortschritt

        fortschritt = (
            f"{werte.studienfortschritt:.2f}"
            .replace(".", ",")
        )

        self._fortschritt_wert.configure(
            text=f"{fortschritt} %"
        )

        self._ects_wert.configure(
            text=(
                f"{werte.erreichte_ects} / "
                f"{werte.gesamt_ects} ECTS"
            )
        )

        self._ects_rest.configure(
            text=f"{werte.fehlende_ects} ECTS verbleibend"
        )

        self._ects_fortschritt.configure(
            value=float(werte.studienfortschritt)
        )

        # SOLL-IST-Vergleich aktualisieren

        self._zeige_soll_ist_vergleich(werte)

        # Übernahme der bereits berechneten Modulanzahlen

        self._module_abgeschlossen_wert.configure(
            text=str(werte.module_abgeschlossen)
        )

        self._module_in_bearbeitung_wert.configure(
            text=str(werte.module_in_bearbeitung)
        )

        self._module_offen_wert.configure(
            text=str(werte.module_offen)
        )

    def _zeige_soll_ist_vergleich(
        self,
        werte: DashboardKennzahlenDTO
    ) -> None:
        """Visualisiert die geplanten und erreichten ECTS."""

        geplante_ects = (
            f"{werte.geplante_ects:.2f}"
            .replace(".", ",")
        )

        self._soll_wert.configure(
            text=f"{geplante_ects} ECTS"
        )

        self._ist_wert.configure(
            text=f"{werte.erreichte_ects} ECTS"
        )

        self._soll_fortschritt.configure(
            maximum=werte.gesamt_ects,
            value=float(werte.geplante_ects)
        )

        self._ist_fortschritt.configure(
            maximum=werte.gesamt_ects,
            value=werte.erreichte_ects
        )

        # Darstellung der ECTS-Abweichung

        abweichung = werte.ects_abweichung

        if abweichung > 0:

            status = "Vor dem Plan"
            stil = "AbweichungPositiv.TLabel"

        elif abweichung < 0:

            status = "Hinter dem Plan"
            stil = "AbweichungNegativ.TLabel"

        else:

            status = "Im Plan"
            stil = "AbweichungNeutral.TLabel"

        abweichung_text = (
            f"{abweichung:+.2f}"
            if abweichung != 0
            else "0.00"
        ).replace(".", ",")

        self._abweichung_wert.configure(
            text=f"{abweichung_text} ECTS – {status}",
            style=stil
        )

    def zeige_modultabelle(
        self,
        zeilen: list[ModulDTO]
    ) -> None:
        """Visualisiert alle übergebenen Module und ihre Bearbeitungsstatus."""

        self.erstelle_oberflaeche()

        # Vorhandene Zeilen entfernen, damit Aktualisierungen
        # keine Duplikate erzeugen.

        for eintrag in self._modultabelle.get_children():
            self._modultabelle.delete(eintrag)

        # Zuordnung der Bearbeitungsstatus zur Darstellung

        statusdarstellung = {
            Bearbeitungsstatus.ABGESCHLOSSEN: (
                "Abgeschlossen",
                "abgeschlossen"
            ),
            Bearbeitungsstatus.IN_BEARBEITUNG: (
                "In Bearbeitung",
                "in_bearbeitung"
            ),
            Bearbeitungsstatus.OFFEN: (
                "Offen",
                "offen"
            )
        }

        # Modulzeilen in die Tabelle einfügen

        for zeile in zeilen:

            status, tag = statusdarstellung[
                zeile.bearbeitungsstatus
            ]

            note = (
                "–"
                if zeile.note is None
                else f"{zeile.note:.2f}".replace(".", ",")
            )

            self._modultabelle.insert(
                "",
                "end",
                values=(
                    zeile.modul_kuerzel,
                    zeile.bezeichnung,
                    zeile.ects,
                    status,
                    note
                ),
                tags=(tag,)
            )

        # Anzahl der dargestellten Module aktualisieren

        anzahl = len(zeilen)

        self._modulanzahl.configure(
            text=(
                f"{anzahl} "
                f"{'Modul' if anzahl == 1 else 'Module'} "
                f"insgesamt"
            )
        )

        self._modultabelle.yview_moveto(0)
        self._modultabelle.xview_moveto(0)

    def starte_ereignisschleife(self) -> None:
        """Startet die Ereignisschleife der grafischen Benutzeroberfläche."""

        self._fenster.mainloop()
