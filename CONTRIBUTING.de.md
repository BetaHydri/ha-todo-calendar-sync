# Mitwirken

Danke für dein Interesse. Fehlerberichte, Ideen, Dokumentationskorrekturen und
Pull Requests sind willkommen. Diese Seite erklärt, wie du ein Issue meldest,
die Tests ausführst und eine Änderung vorbereitest.

## Issue melden

Eröffne ein Issue auf GitHub und gib an:

- Deine Home-Assistant-Version und die Installationsart.
- Das Debug-Protokoll der fehlgeschlagenen Aktualisierung (private Daten
  entfernen).
- Die Kalender-Integration, die du nutzt.

Wie du Debug-Logging einschaltest, steht in der
[Fehlersuche](docs/de/fehlersuche.md).

## Entwicklungsumgebung einrichten

Du brauchst Python 3.13 oder neuer. Die Unit-Tests decken die Planungslogik ab,
die keine Home-Assistant-Importe hat, sie laufen also ohne Home-Assistant-
Installation.

```powershell
python -m unittest discover -s tests -v
python -m compileall -q custom_components
```

Um eine Änderung in Home Assistant auszuprobieren, kopiere
`custom_components/todo_local_calendar_sync` nach `/config/custom_components/`,
starte Home Assistant neu und schalte Debug-Logging für die Integration ein.

## Projektaufbau

| Pfad                                          | Inhalt                         |
|:----------------------------------------------|:-------------------------------|
| `custom_components/todo_local_calendar_sync/` | Die Integration                |
| `.../logic.py`                                | Reine Planungslogik, getestet  |
| `.../manager.py`                              | Listener und Kalenderzugriff   |
| `.../config_flow.py`                          | Einrichtung und Optionen       |
| `.../translations/`                           | `en.json` und `de.json`        |
| `tests/`                                      | Unit-Tests der Logik           |
| `docs/en/`, `docs/de/`                        | Dokumentation                  |

## Richtlinien

- Halte die Löschregel streng. Die Integration darf nur ganztägige Termine
  löschen, die exakt `<Titel> (<Zahl>)` heißen, und Termine zur Uhrzeit, die
  sie selbst gespeichert hat.
- Lege Entscheidungen in `logic.py` ab und decke sie mit Tests ab. Halte
  `manager.py` dünn.
- Halte die Schlüssel von `en.json` und `de.json` identisch.
- Verwende in Übersetzungstexten kein `<`, `>`, `{` oder `}`. Die Oberfläche
  liest sie als Markup und zeigt einen Übersetzungsfehler.
- Schreibe jedes Dokument auf Englisch und Deutsch und ändere beide Sprachen im
  selben Pull Request. Sprichst du kein Deutsch, schreibe das in den Pull
  Request, dann ergänzt ein Maintainer die Übersetzung.
- Ergänze eine Zeile im Abschnitt `Unreleased` des
  [Änderungsprotokolls](CHANGELOG.md).

## Commit-Nachrichten

Nutze [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/):

```text
<type>[(scope)]: <description>
```

- Verwende den Imperativ, Kleinschreibung und keinen Punkt am Ende.
- Halte die erste Zeile bei höchstens 72 Zeichen.
- Übliche Typen: `feat`, `fix`, `docs`, `test`, `refactor`, `chore`.

## Dokumentationsstil

- Verwende in englischen Dokumenten amerikanisches Englisch.
- Ein H1 pro Datei, Überschriften in Satzschreibweise, Zeilen mit höchstens 80
  Zeichen außer bei Links, Tabellen und Codeblöcken.
- Beende jede Seite mit einem Abschnitt `Siehe auch` (englisch `See Also`) und
  genau einem Zeilenumbruch.

## Checkliste für Pull Requests

- [ ] Die Tests laufen durch.
- [ ] Die Dokumentation passt zum Verhalten.
- [ ] Englische und deutsche Dokumente sind beide aktualisiert.
- [ ] Das Änderungsprotokoll hat einen Eintrag.

## Siehe auch

- [README](README.de.md)
- [Änderungsprotokoll](CHANGELOG.md)
- [Entwurfsentscheidungen](docs/de/entwurfsentscheidungen.md)
- [English: Contributing](CONTRIBUTING.md)
