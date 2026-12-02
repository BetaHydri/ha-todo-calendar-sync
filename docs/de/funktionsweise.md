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
    C --> D[Termine der letzten 60 Tage bis morgen lesen]
    D --> E[Plan: löschen, aktualisieren oder anlegen]
    E --> F[Plan über die Kalender-Entität ausführen]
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

| Feld         | Wert                                                       |
|:-------------|:-----------------------------------------------------------|
| Titel        | `<Titel> (<Anzahl offener Einträge>)`                      |
| Beginn       | Heute, ganztägig                                           |
| Ende         | Morgen (das Enddatum ganztägiger Termine ist exklusiv)     |
| Beschreibung | Eine Zeile `- <Eintrag>` pro offenem Eintrag, leer wenn abgeschaltet |

Das Datum ist heute in der Zeitzone von Home Assistant, daher liegt der Termin
nach dem Nachtlauf auf dem neuen Tag.

## Was geändert wird

Die Integration betrachtet die Termine von 60 Tagen zurück bis zum Tag nach
morgen und behandelt nur Termine, deren Titel exakt auf `<Titel> (<Zahl>)`
passt. Dann plant sie:

- Keine offenen Einträge: Den Termin von heute löschen.
- Offene Einträge und kein Termin für heute: Ihn anlegen.
- Offene Einträge und ein Termin für heute: Ihn an Ort und Stelle
  aktualisieren, wenn Titel oder Beschreibung abweichen, sonst in Ruhe lassen.
  Duplikate von heute werden gelöscht.
- Termine früherer Tage: Löschen. Mit **Termine vergangener Tage löschen** aus
  bleiben sie.
- Termine späterer Tage: Nie anfassen.

Manuelle Termine und Termine anderer Listen bleiben, weil der Name vollständig
verglichen wird.

## Direkter Kalenderzugriff

Die Integration liest die Liste mit der Aktion `todo.get_items` und spricht die
Kalender-Entität direkt an. Sie braucht kein Skript, keinen `shell_command` und
kein Zugriffstoken. Version 0.1 nutzt den Local Calendar, der Termine anlegen,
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
