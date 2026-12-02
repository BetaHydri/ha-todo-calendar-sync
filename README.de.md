# To-do Local Calendar Sync für Home Assistant

[English](README.md) | [Deutsch](README.de.md)

[![Öffne dieses Repository im Home-Assistant-Marketplace.][market-badge]][market-link]
[![Füge die Integration deiner Home-Assistant-Instanz hinzu.][add-badge]][add-link]

Zeigt die offenen Einträge einer Home-Assistant-Todo-Liste als ganztägige
Termine in einem Local Calendar, an ihrem Fälligkeitstag oder heute. Du fügst
die Integration pro Liste in der Oberfläche hinzu. Sie braucht keine Skripte,
kein YAML und keine Zugriffstokens.

[market-badge]: https://my.home-assistant.io/badges/hacs_repository.svg
[market-link]: https://my.home-assistant.io/redirect/hacs_repository/?owner=BetaHydri&repository=ha-todo-calendar-sync&category=integration
[add-badge]: https://my.home-assistant.io/badges/config_flow_start.svg
[add-link]: https://my.home-assistant.io/redirect/config_flow_start/?domain=todo_local_calendar_sync

## Screenshots

Die offenen Einträge einer Todo-Liste (links) werden zu einem ganztägigen
Termin im Kalender (rechts). Der Titel des Termins zeigt die Anzahl der offenen
Einträge, die Beschreibung listet sie auf.

| Todo-Liste                                         | Termin im Kalender                                       |
|:---------------------------------------------------|:---------------------------------------------------------|
| ![Die Todo-Liste Einkaufsliste mit zwei offenen und sechs erledigten Einträgen](images/todo-list.png) | ![Der Termin Einkaufen (2) im Kalender mit den zwei offenen Einträgen in der Beschreibung](images/calendar-event.png) |

Jede Liste ist ein eigener Eintrag der Integration, jeweils mit eigenen
Optionen:

| Einträge pro Liste                                 | Optionen eines Eintrags                                  |
|:---------------------------------------------------|:---------------------------------------------------------|
| ![Die Integrationsseite mit vier Einträgen: Battery Issues, Contact Issues, Einkaufen und Zigbee Issues](images/integration-entries.png) | ![Der Optionen-Dialog des Eintrags Battery Issues](images/options.png) |

## Was es macht

Eine Todo-Liste mit drei offenen Einträgen erscheint im Kalender so:

```text
Einkaufsliste (3)        ganztägiger Termin, heute
- Milch
- Brot
- Kaffee
```

Erledigst du einen Eintrag, heißt der Termin `Einkaufsliste (2)`. Ist der
letzte erledigt, verschwindet der Termin.

Gibst du einem Eintrag ein Fälligkeitsdatum oder eine Uhrzeit, erscheint er
stattdessen im Termin dieses Tages, mit der Uhrzeit vorn:

```text
Einkaufsliste (1)        ganztägiger Termin, 3. Dezember 2027
- 20:30 Brot kaufen
```

Der Eintrag bekommt zusätzlich einen eigenen Termin zu dieser Uhrzeit,
standardmäßig 30 Minuten lang:

```text
20:30 - 21:00  Brot kaufen
```

## Funktionen

- Ganztägige Termine pro Liste, benannt `<Titel> (<Anzahl der Einträge>)`, mit
  den Einträgen in der Beschreibung.
- Fälligkeit: Ein Eintrag mit Fälligkeitsdatum oder -zeit erscheint im Termin
  dieses Tages, mit der Uhrzeit vorn. Einträge ohne Fälligkeit und
  überfällige Einträge mit ihrem ursprünglichen Datum erscheinen im Termin von
  heute.
- Termine zur Fälligkeitszeit: Ein Eintrag mit Fälligkeitszeit bekommt
  zusätzlich einen eigenen Termin zu dieser Uhrzeit. Bei Listen mit Terminen
  können überfällige Einträge an ihrem Tag bleiben, statt auf heute zu wandern.
- Aktualisierung kurz nach einer Listenänderung und jede Nacht, damit offene
  Einträge auf den aktuellen Tag wandern. Der Termin wird an Ort und Stelle
  aktualisiert.
- Optionaler Verlauf: Termine vergangener Tage bleiben erhalten.
- Sichere Bereinigung: Nur Termine mit exakt dem Namen `<Titel> (<Zahl>)`
  werden angefasst, manuelle Termine nie.
- Mehrere Listen: Füge die Integration pro Liste hinzu, mit gemeinsamem
  Kalender oder eigenem Kalender für jede Liste.
- Einrichtung und Änderungen in der Oberfläche. Debug-Logging ist ein Klick
  auf der Integrationsseite.

## Warum ein Kalender

Eine To-do-Liste zeigt, was offen ist. Ein Kalender zeigt, wann. Als Termine
bekommst du:

- Eine Ansicht für Termine und Aufgaben, in der Kalenderkarte, auf der
  Kalenderseite und überall sonst, wo der Kalender gelesen wird.
- Die Anzahl im Titel, damit du siehst, wie viel offen ist, ohne die Liste zu
  öffnen.
- Fälligkeiten in der Monats- und Wochenansicht, die Einträge in der
  Beschreibung.
- Eine Kalender-Entität, die `on` ist, solange offene Einträge existieren. Nutze
  sie als Bedingung oder als Zustand einer Dashboard-Kachel.
- Erinnerungen ohne zusätzliche Helfer: Lies die Einträge des Tages mit
  `calendar.get_events` und setze sie in eine Benachrichtigung am Morgen.
- Optionaler Verlauf vergangener Tage.

Ein eigener Kalender hält Aufgaben getrennt von Terminen. Die
[Konfigurationsanleitung](docs/de/konfiguration.md) zeigt eine Problemliste,
die Automationen füllen und der Kalender anzeigt.

## Voraussetzungen

- Home Assistant 2026.11.0 oder neuer. Getestet mit 2026.11.3.
- Die Integration Local Calendar mit einem Kalender und eine Todo-Liste.

## Installation

Öffne mit dem ersten Button oben das Repository im Marketplace
(**Einstellungen** > **Marketplace**) und installiere **To-do Local Calendar
Sync**. Starte Home Assistant neu, wenn es dich dazu auffordert. Nutze dann den
zweiten Button oder gehe zu **Einstellungen** > **Geräte & Dienste** >
**Integration hinzufügen** und wähle die Liste und den Kalender.

Die [Installationsanleitung](docs/de/installation.md) beschreibt auch die
manuelle Installation und jeden Schritt im Detail.

## Dokumentation

| Thema                  | English                                            | Deutsch                                            |
|:-----------------------|:---------------------------------------------------|:---------------------------------------------------|
| Installation           | [installation.md](docs/en/installation.md)         | [installation.md](docs/de/installation.md)         |
| Konfiguration          | [configuration.md](docs/en/configuration.md)       | [konfiguration.md](docs/de/konfiguration.md)       |
| Funktionsweise         | [how-it-works.md](docs/en/how-it-works.md)         | [funktionsweise.md](docs/de/funktionsweise.md)     |
| Fehlersuche            | [troubleshooting.md](docs/en/troubleshooting.md)   | [fehlersuche.md](docs/de/fehlersuche.md)           |
| Entwurfsentscheidungen | [design-decisions.md](docs/en/design-decisions.md) | [entwurfsentscheidungen.md](docs/de/entwurfsentscheidungen.md) |

## Bekannte Grenzen

- Der Zustand einer Todo-Entität ist die Anzahl offener Einträge. Ein Eintrag,
  der nur umbenannt wird oder nur ein neues Fälligkeitsdatum oder eine neue
  Uhrzeit bekommt, löst keine Aktualisierung aus. Der nächste Nachtlauf oder die
  nächste Änderung der Anzahl übernimmt ihn. Die Aktion
  `todo_local_calendar_sync.rebuild` aktualisiert alle Termine auf einmal.
- Unterstützt wird nur der Local Calendar.
- Fälligkeiten brauchen eine Liste, die sie unterstützt, etwa Local To-do. Die
  eingebaute Einkaufsliste (Shopping list) tut das nicht, daher erscheinen
  alle ihre Einträge im Termin von heute.

Mehr dazu in den [Entwurfsentscheidungen](docs/de/entwurfsentscheidungen.md).

## Lizenz

MIT, siehe [LICENSE](LICENSE).

## Siehe auch

- [Mitwirken](CONTRIBUTING.de.md)
- [Änderungsprotokoll](CHANGELOG.md)
- [Local-Calendar-Integration](https://www.home-assistant.io/integrations/local_calendar/)
- [Local-To-do-Integration](https://www.home-assistant.io/integrations/local_todo/)
