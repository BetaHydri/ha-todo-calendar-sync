# To-do Local Calendar Sync für Home Assistant

[English](README.md) | [Deutsch](README.de.md)

[![Öffne dieses Repository im Home-Assistant-Marketplace.][market-badge]][market-link]
[![Füge die Integration deiner Home-Assistant-Instanz hinzu.][add-badge]][add-link]

Zeigt die offenen Einträge einer Home-Assistant-Todo-Liste als einen
ganztägigen Termin in einem Local Calendar. Du fügst die Integration pro Liste
in der Oberfläche hinzu. Sie braucht keine Skripte, kein YAML und keine
Zugriffstokens.

[market-badge]: https://my.home-assistant.io/badges/hacs_repository.svg
[market-link]: https://my.home-assistant.io/redirect/hacs_repository/?owner=BetaHydri&repository=ha-todo-calendar-sync&category=integration
[add-badge]: https://my.home-assistant.io/badges/config_flow_start.svg
[add-link]: https://my.home-assistant.io/redirect/config_flow_start/?domain=todo_local_calendar_sync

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

## Funktionen

- Ein ganztägiger Termin pro Liste, benannt `<Titel> (<Anzahl offener
  Einträge>)`, mit den Einträgen in der Beschreibung.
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
  der nur umbenannt wird, löst keine Aktualisierung aus. Der nächste Nachtlauf
  oder die nächste Änderung der Anzahl übernimmt ihn. Die Aktion
  `todo_local_calendar_sync.rebuild` aktualisiert alle Termine auf einmal.
- Version 0.1 unterstützt nur den Local Calendar.

Mehr dazu in den [Entwurfsentscheidungen](docs/de/entwurfsentscheidungen.md).

## Lizenz

MIT, siehe [LICENSE](LICENSE).

## Siehe auch

- [Mitwirken](CONTRIBUTING.de.md)
- [Änderungsprotokoll](CHANGELOG.md)
- [Local-Calendar-Integration](https://www.home-assistant.io/integrations/local_calendar/)
- [Local-To-do-Integration](https://www.home-assistant.io/integrations/local_todo/)
