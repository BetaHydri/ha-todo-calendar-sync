# Konfiguration

Alle Einstellungen der Integration und einige typische Einrichtungen. Alles
wird in der Oberfläche eingestellt, nichts braucht YAML.

## Felder bei der Einrichtung

Diese Felder siehst du beim Hinzufügen einer Liste.

| Feld           | Standard            | Beschreibung                              |
|:---------------|:--------------------|:------------------------------------------|
| Todo-Liste     | keiner (Pflicht)    | Die Liste, deren offene Einträge erscheinen |
| Local Calendar | keiner (Pflicht)    | Der Local Calendar, der den Termin erhält |
| Termintitel    | Name der Liste      | Der Termin heißt `<Titel> (<Zahl>)`       |

Die Bereinigung löscht nur Termine mit exakt diesem Namen, manuelle Termine
bleiben also unberührt. Zwei Listen im selben Kalender brauchen verschiedene
Titel. Die Einrichtung lehnt einen Titel ab, den eine andere Liste in diesem
Kalender schon verwendet.

## Optionen

Öffne **Einstellungen** > **Geräte & Dienste** > **To-do Local Calendar Sync**
und wähle beim Eintrag der Liste **Konfigurieren**. Eine Änderung wirkt sofort.

| Option                                      | Standard   | Beschreibung                |
|:--------------------------------------------|:-----------|:----------------------------|
| Termintitel                                 | bei Einrichtung | Name des Termins       |
| Bei Listenänderung aktualisieren            | an         | Aktualisierung, wenn sich die Anzahl ändert |
| Offene Einträge auf den neuen Tag mitnehmen | an         | Aktualisierung jede Nacht   |
| Termine vergangener Tage löschen            | an         | Aus behält die Termine als Verlauf |
| Einträge in der Beschreibung auflisten      | an         | Aus lässt die Beschreibung leer |
| Einträge an ihrem Fälligkeitstag anzeigen   | an         | Einträge erscheinen im Termin ihres Fälligkeitstags |
| Überfällige Einträge auf heute mitnehmen   | an         | Aus lässt einen überfälligen Eintrag am Fälligkeitstag |
| Termin für Einträge mit Fälligkeitszeit anlegen | an    | Zusätzlicher Termin zur Uhrzeit |
| Dauer dieser Termine                        | 30 Minuten | Länge dieses Termins |
| Zeit des Nachtlaufs                         | `00:05:00` | Gilt, wenn das Mitnehmen aktiv ist |
| Beruhigungszeit                             | 60 Sekunden | Die Anzahl muss so lange unverändert bleiben |

Sind beide Aktualisierungsoptionen aus, ändert sich der Termin nur beim Start
von Home Assistant und über die folgende Aktion.

Die Beruhigungszeit verhindert eine Aktualisierung für jeden einzelnen
Eintrag, wenn du mehrere Einträge hintereinander hinzufügst.

## Aktion

`todo_local_calendar_sync.rebuild` aktualisiert die Termine aller Listen
sofort. Nutze sie unter **Entwicklerwerkzeuge** > **Aktionen**, um eine
Einrichtung zu testen, oder in eigenen Automationen.

## Fälligkeitsdatum

Setze bei einem Eintrag der Todo-Liste ein Fälligkeitsdatum oder ein Datum mit
Uhrzeit. Der Eintrag erscheint dann im Termin dieses Tages, mit der Uhrzeit
vorn:

```text
Einkaufsliste (2)        ganztägiger Termin, 3. Dezember 2027
- 20:30 Brot kaufen
- Geschenk
```

Die Integration liest das Fälligkeitsfeld des Eintrags. Daten im Text des
Eintrags liest sie nicht. Die Liste muss Fälligkeiten unterstützen. Die
Local-To-do-Liste kann das, die eingebaute Einkaufsliste (Shopping list) nicht,
daher bleiben alle ihre Einträge im Termin von heute. Einträge ohne
Fälligkeit bleiben ebenfalls im Termin von heute. Ein offener Eintrag, dessen
Fälligkeitstag vorbei ist, wandert in den Termin von heute und zeigt das
ursprüngliche Datum:

```text
- Brot kaufen (überfällig seit 2026-12-01 20:30)
```

Schalte **Einträge an ihrem Fälligkeitstag anzeigen** aus, um alle Einträge in
den Termin von heute zu legen.

Eine Änderung nur des Fälligkeitsdatums lässt die Anzahl offener Einträge
gleich und löst daher keine Aktualisierung aus. Die nächste Änderung der
Anzahl, der Nachtlauf oder die Aktion `todo_local_calendar_sync.rebuild`
übernimmt sie.

### Termine zur Fälligkeitszeit

Ein Eintrag mit Fälligkeitszeit bekommt zusätzlich einen eigenen Termin zu
dieser Uhrzeit. Der Termin heißt wie der Eintrag. Die Todo-Liste speichert eine
Uhrzeit, aber keine Länge, daher kommt die Länge aus der Option **Dauer dieser
Termine**:

```text
18:00 - 18:30  Brot kaufen
```

Der Eintrag steht weiter auch im ganztägigen Termin seines Tages. Änderst du die
Uhrzeit oder den Namen des Eintrags, wandert oder heißt der Termin entsprechend.
Erledigst oder löschst du den Eintrag, wird der Termin gelöscht.

Die Integration findet diese Termine über ihre eigene Liste dessen, was sie
angelegt hat, nicht über den Namen, daher berührt sie nie deine anderen
Termine. Bearbeitest du einen solchen Termin von Hand, überschreibt die nächste
Aktualisierung deine Änderung. Löschst du einen von Hand, legt die nächste
Aktualisierung ihn neu an.

Schalte **Termin für Einträge mit Fälligkeitszeit anlegen** aus, wenn du nur
den ganztägigen Termin willst.

### Listen mit Terminen

Schalte für eine Liste mit Terminen **Überfällige Einträge auf heute mitnehmen**
aus. Ein überfälliger Eintrag bleibt dann an seinem Fälligkeitstag, im
ganztägigen Termin und im Termin zur Uhrzeit, bis du ihn erledigst. Der Kalender
zeigt weiter, was aus der Vergangenheit noch offen ist, und nichts erscheint
doppelt. Erledigst du den Eintrag, werden seine Termine gelöscht, oder als
Verlauf behalten, wenn **Termine vergangener Tage löschen** aus ist.

Jede Liste hat einen eigenen Eintrag und eigene Optionen, daher kann eine
Einkaufsliste Einträge auf heute mitnehmen, während eine Liste mit Terminen das
nicht tut.

## Typische Einrichtungen

### Verlauf behalten

Schalte **Termine vergangener Tage löschen** aus. Die Integration legt jede
Nacht einen neuen Termin für den neuen Tag an und lässt die älteren stehen. So
siehst du rückblickend, was an jedem Tag offen war. Ersetzt wird nur der Termin
des aktuellen Tages.

### Mehrere Listen in einem Kalender

Füge die Integration für jede Liste einmal hinzu und wähle denselben Kalender.
Gib den Listen verschiedene Titel, zum Beispiel `Einkaufsliste` und
`Packliste`. Die Bereinigung einer Liste berührt nie die Termine der anderen,
weil der Name vollständig verglichen wird. Aus demselben Grund ist ein Titel
unproblematisch, der am Anfang eines anderen steht, etwa `Einkauf` und
`Einkauf Garten`.

### Ein eigener Kalender pro Liste

Lege pro Liste einen Local Calendar an unter **Einstellungen** > **Geräte &
Dienste** > **Integration hinzufügen** > **Local Calendar**. Füge dann jede
Liste mit ihrem eigenen Kalender hinzu. Die Bereinigung durchsucht nur den
Kalender, den sie bekommt, die Listen sind also völlig getrennt und dürfen
sogar denselben Titel haben.

Ein Eintrag schreibt immer in genau einen Kalender. Soll eine Liste in zwei
Kalendern erscheinen, füge sie zweimal mit je einem anderen Kalender hinzu.

### Verschiedene Farben pro Liste

Home Assistant färbt Termine nach Kalender, nicht nach Termin, daher teilen
sich alle Listen eines Kalenders eine Farbe. Für eine eigene Farbe pro Liste
gib jeder Liste einen eigenen Kalender (siehe oben).

### Nur nachts aktualisieren

Schalte **Bei Listenänderung aktualisieren** aus. Der Termin ändert sich dann
einmal pro Nacht. Das passt zu Listen, die sich oft ändern und keine
Live-Ansicht brauchen.

### Nur bei Änderungen aktualisieren

Schalte **Offene Einträge auf den neuen Tag mitnehmen** aus. Der Termin bleibt
an dem Tag, an dem er zuletzt aufgebaut wurde, und wandert erst bei einer
Listenänderung auf einen neuen Tag.

### Erinnerungen und Automationen

Ein Termin zur Uhrzeit ist ein normaler Kalendertermin, daher kann der
Kalender-Trigger von Home Assistant zu dieser Zeit eine Automation starten. Du
legst einen Eintrag mit Fälligkeitszeit in der Liste an, und die Automation
läuft, wenn die Zeit kommt. Erledigst du den Eintrag vorher, wird der Termin
gelöscht, und die Erinnerung löst nicht aus.

```yaml
mode: queued
triggers:
  - trigger: calendar
    event: start
    entity_id: calendar.erinnerungen
    # offset: "-00:10:00"  # zehn Minuten vor der Uhrzeit
conditions:
  - condition: template
    value_template: "{{ not trigger.calendar_event.all_day }}"
actions:
  - action: persistent_notification.create
    data:
      message: "{{ trigger.calendar_event.summary }}"
```

Gut zu wissen:

- Die Bedingung ist nötig, weil die Liste ihre ganztägigen Termine im selben
  Kalender hat und sie um 0:00 beginnen. Die Bedingung lässt nur die Termine
  zur Uhrzeit übrig. Ein eigener Kalender für die Liste hält andere Kalender
  aus der Automation heraus.
- Der Termin heißt wie der Eintrag, daher ist `trigger.calendar_event.summary`
  der Text des Eintrags.
- Home Assistant liest Kalender für Trigger nur alle 15 Minuten. Plane
  Erinnerungen mehr als 15 Minuten im Voraus, sonst löst ein Trigger
  möglicherweise nicht aus. Nutze die Modi `queued` oder `parallel`, damit
  Termine zur selben Zeit alle laufen.
- Fälligkeitszeiten brauchen eine Liste, die sie unterstützt, etwa Local To-do,
  siehe [Fälligkeitsdatum](#fälligkeitsdatum).

### Titel

Der Titel wird beim Hinzufügen der Liste gespeichert. Ein späteres Umbenennen
der Todo-Liste ändert ihn nicht. Änderst du den Titel in den Optionen, bleiben
Termine mit dem alten Titel im Kalender und müssen von Hand gelöscht werden.

## Siehe auch

- [Installation](installation.md)
- [Funktionsweise](funktionsweise.md)
- [Fehlersuche](fehlersuche.md)
- [English: Configuration](../en/configuration.md)
