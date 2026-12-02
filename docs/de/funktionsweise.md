# Funktionsweise

Für jede Liste liest die Integration die offenen Einträge, vergleicht sie mit
den Terminen im Kalender und ändert nur, was abweicht. Diese Seite erklärt die
Trigger, die Regeln und die Fehlerbehandlung.

## Überblick

```mermaid
flowchart TD
    A[Trigger: Liste geändert, Nachtzeit, Start oder Aktion] --> B{Liste und Kalender verfügbar?}
    B -- nein --> Z[Überspringen, beim nächsten Trigger erneut]
    B -- ja --> C[todo.get_items: offene Einträge]
    C --> D[Termine von 60 Tagen zurück bis zwei Jahre voraus lesen]
    D --> E[Plan der ganztägigen Termine: löschen, aktualisieren oder anlegen]
    E --> F[Plan über die Kalender-Entität ausführen]
    F --> G[Termine zur Uhrzeit planen und ausführen]
```

## Trigger

| Trigger          | Löst aus                                                      |
|:-----------------|:--------------------------------------------------------------|
| Liste geändert   | Wenn sich der Todo-Zustand änderte und für die Beruhigungszeit so blieb |
| Nachts           | Jeden Tag zur Nachtzeit (Standard 00:05)                      |
| Start            | Wenn Home Assistant gestartet ist und beim Hinzufügen oder Neuladen des Eintrags |
| Aktion           | Wenn du `todo_local_calendar_sync.rebuild` ausführst          |

Der Zustand einer Todo-Entität ist die Anzahl offener Einträge. Die Integration
ignoriert Wechsel von oder nach `unavailable` und `unknown`, daher löst ein
Neustart oder ein kurzer Verbindungsabbruch keine Aktualisierung aus. Eine neue
Änderung während der Beruhigungszeit startet das Warten neu, daher löst eine
Serie von Änderungen eine einzige Aktualisierung aus.

Aktualisierungen einer Liste überlappen sich nie. Ist die Liste oder der
Kalender in dem Moment nicht verfügbar, überspringt die Integration die
Aktualisierung und versucht es beim nächsten Trigger erneut.

## Der Termin

Für jeden Tag mit offenen Einträgen gibt es einen Termin.

![Ein ganztägiger Termin mit der Anzahl der offenen Einträge im Titel und den Einträgen in der Beschreibung](../../images/calendar-event.png)

| Feld         | Wert                                                       |
|:-------------|:-----------------------------------------------------------|
| Titel        | `<Titel> (<Anzahl der Einträge dieses Tages>)`             |
| Beginn       | Der Tag der Einträge, ganztägig                            |
| Ende         | Der Folgetag (das Enddatum ganztägiger Termine ist exklusiv) |
| Beschreibung | Eine Zeile `- <Eintrag>` pro Eintrag, leer wenn abgeschaltet |

Die Tage gelten in der Zeitzone von Home Assistant, daher liegen die Einträge
ohne Fälligkeit nach dem Nachtlauf im Termin des neuen Tages.

## Fälligkeitsdatum

Mit **Einträge an ihrem Fälligkeitstag anzeigen** an liest die Integration das
Fälligkeitsdatum oder die Fälligkeitszeit, die die Todo-Liste für jeden
offenen Eintrag speichert. Daten im Text des Eintrags liest sie nicht.

| Eintrag              | Erscheint in         | Zeile                                      |
|:---------------------|:---------------------|:-------------------------------------------|
| Ohne Fälligkeit      | Termin von heute     | `- Milch`                                  |
| Datum, keine Zeit    | Termin dieses Tages  | `- Milch`                                  |
| Datum und Zeit       | Termin dieses Tages  | `- 20:30 Milch`                            |
| Tag ist vorbei       | Termin von heute     | `- Milch (überfällig seit 2026-12-01 20:30)` |

In einem Termin stehen die überfälligen Einträge zuerst, dann die Einträge mit
Uhrzeit nach Uhrzeit sortiert, dann der Rest in Listenreihenfolge. Eine Zeit
mit Zeitzone wird in die Zeitzone von Home Assistant umgerechnet. Der Hinweis
lautet `überfällig seit` auf Deutsch und `overdue since` auf Englisch, andere
Sprachen nutzen den englischen Text.

Die letzte Zeile gilt, solange **Überfällige Einträge auf heute mitnehmen** an
ist. Ist die Option aus, bleibt ein Eintrag, dessen Tag vorbei ist, im Termin
seines Fälligkeitstags, bis er erledigt ist.

## Termine zur Fälligkeitszeit

Ein Eintrag mit Fälligkeitszeit bekommt zusätzlich einen Termin zu dieser
Uhrzeit, benannt wie der Eintrag, mit der Länge aus den Optionen. Der Kalender
gibt beim Anlegen eines Termins keine ID zurück, daher merkt sich die
Integration in einer eigenen Speicherdatei, welcher Termin zu welchem Eintrag
gehört: `.storage/todo_local_calendar_sync.<Eintrags-ID>`. Sie findet,
verschiebt und löscht diese Termine nur über diese Liste, nie über den Namen,
daher wird kein anderer Termin angefasst.

| Eintrag                                       | Termin zur Fälligkeitszeit      |
|:----------------------------------------------|:-------------------------------|
| Zeit heute oder später                        | Angelegt, verschoben oder umbenannt |
| Überfällig, **Überfällige Einträge mitnehmen** an | Keiner, er steht im ganztägigen Termin von heute |
| Überfällig, **Überfällige Einträge mitnehmen** aus | Bleibt an seinem Fälligkeitstag |
| Erledigt, gelöscht, ohne Zeit, Option abgeschaltet | Gelöscht                    |

Der Termin eines früheren Tages bleibt als Verlauf, wenn **Termine vergangener
Tage löschen** aus ist. Ein von Hand gelöschter Termin wird bei der nächsten
Aktualisierung neu angelegt. Beim Entfernen des Eintrags wird die Speicherdatei
entfernt, die Termine bleiben.

## Was geändert wird

Die Integration betrachtet die Termine von 60 Tagen zurück bis zwei Jahre
voraus, oder bis zum spätesten Fälligkeitstag, wenn der später liegt. Ist
**Überfällige Einträge auf heute mitnehmen** aus, schaut sie bis zum ältesten
Fälligkeitstag zurück, wenn der früher liegt. Sie behandelt nur ganztägige
Termine, deren Titel exakt auf `<Titel> (<Zahl>)` passt. Dann plant sie für
jeden Tag:

- Einträge und kein Termin: Den Termin anlegen.
- Einträge und ein Termin: Ihn an Ort und Stelle aktualisieren, wenn Titel oder
  Beschreibung abweichen, sonst in Ruhe lassen. Duplikate des Tages werden
  gelöscht.
- Keine Einträge und ein Termin: Ihn löschen. Das entfernt auch den Termin
  eines Tages, dessen Einträge erledigt wurden oder ein anderes Datum bekamen.
- Termine früherer Tage: Löschen. Mit **Termine vergangener Tage löschen** aus
  bleiben sie.

Manuelle Termine und Termine anderer Listen bleiben, weil der Name vollständig
verglichen wird.

## Direkter Kalenderzugriff

Die Integration liest die Liste mit der Aktion `todo.get_items` und spricht die
Kalender-Entität direkt an. Sie braucht kein Skript, keinen `shell_command` und
kein Zugriffstoken. Sie nutzt den Local Calendar, der Termine anlegen,
ändern und löschen kann. Kann ein Kalender nicht alle drei, schreibt die
Integration eine Warnung ins Protokoll und tut nichts.

## Fehlerbehandlung

Die Integration schreibt eine Warnung oder einen Fehler ins Protokoll und ändert
den Kalender nicht, wenn etwas fehlschlägt: Liste oder Kalender sind nicht
verfügbar, der Kalender kann nicht anlegen, ändern und löschen, oder Home
Assistant meldet einen Fehler. Der nächste Trigger versucht es erneut.
Schalte Debug-Logging ein, um jeden Schritt zu sehen (siehe
[Fehlersuche](fehlersuche.md)).

## Siehe auch

- [Installation](installation.md)
- [Konfiguration](konfiguration.md)
- [Fehlersuche](fehlersuche.md)
- [Entwurfsentscheidungen](entwurfsentscheidungen.md)
- [English: How it works](../en/how-it-works.md)
