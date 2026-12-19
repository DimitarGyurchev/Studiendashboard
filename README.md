# Studiendashboard

## Projektbeschreibung

Das Studiendashboard wurde im Rahmen des Moduls
„Objektorientierte und funktionale Programmierung mit Python“
(DLBDSOOFPP01_D) entwickelt.

Die Anwendung ermöglicht die übersichtliche Darstellung und
Auswertung des individuellen Studienfortschritts.

## Funktionsumfang

- Darstellung der erreichten und fehlenden ECTS-Punkte
- Berechnung des prozentualen Studienfortschritts
- Berechnung des aktuellen Notendurchschnitts
- Vergleich mit der angestrebten Zielnote
- Berechnung der verbleibenden Studiendauer
- Vergleich des tatsächlichen mit dem geplanten Studienfortschritt
- Übersicht der Module und ihres Bearbeitungsstatus
- Laden und Speichern von Studiendaten im JSON-Format
  auf Anwendungsebene

Die grafische Benutzeroberfläche dient der Darstellung
der Studiendaten und ermöglicht keine direkte Bearbeitung.

## Architektur

Die Anwendung basiert auf einer Schichtenarchitektur
mit klar getrennten Verantwortlichkeiten:

- Domain: Fachklassen und fachliche Regeln
- Service: Berechnung der studienbezogenen Kennzahlen
- Repository: Persistenz der Studiendaten
- Controller: Koordination der Anwendungslogik
- View: Grafische Darstellung der Daten
- DTO: Strukturierte Datenübergabe an die View
- Application: Initialisierung und Start der Anwendung

Die Implementierung orientiert sich am UML-Klassenmodell
der vorherigen Projektphasen.

## Technische Voraussetzungen

- Python 3.15.2 (verwendete Entwicklungsumgebung)
- Tkinter
- Git (bei Bezug über GitHub)

Die Anwendung verwendet ausschließlich Module der
Python-Standardbibliothek. Zusätzliche Python-Pakete
müssen nicht installiert werden.

## Installation und Start

Repository klonen:

```bash
git clone https://github.com/DimitarGyurchev/Studiendashboard.git
cd Studiendashboard
```

Virtuelle Umgebung unter Windows erstellen
(mit der vorgesehenen Python-Version):

```powershell
python --version
python -m venv .venv
```

Anwendung starten:

```powershell
.\.venv\Scripts\python.exe main.py
```

## Tests

Zur Überprüfung der fachlichen Logik, Datenpersistenz,
Anwendungssteuerung und Benutzeroberfläche wurden
automatisierte Tests mit unittest erstellt.

Ausführung der Tests:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

## Autor

Dimitar Gyurchev

IU Internationale Hochschule

Bachelor Softwareentwicklung