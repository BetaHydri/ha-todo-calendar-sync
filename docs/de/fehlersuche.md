# Fehlersuche

Finde die Ursache für einen fehlenden, falschen oder doppelten Termin. Beginne
mit Debug-Logging und schlage dann das Symptom unten nach.

## Debug-Logging einschalten

Die Integration schreibt jeden Schritt auf Debug-Ebene ins Home-Assistant-
Protokoll. So siehst du es:

1. Gehe zu **Einstellungen** > **Geräte & Dienste** und öffne **To-do Local
   Calendar Sync**.
2. Wähle die drei Punkte neben der Integration und **Debug-Protokollierung
   aktivieren**.
3. Löse das Problem aus, zum Beispiel durch eine Änderung der Liste.
4. Wähle **Debug-Protokollierung deaktivieren**. Home Assistant lädt die
   Protokolldatei herunter.

Du kannst es auch in der `configuration.yaml` einschalten:

```yaml
logger:
  logs:
    custom_components.todo_local_calendar_sync: debug
```

Typische Zeilen:

```text
todo.einkaufsliste changed from 1 to 2, rebuilding in 60.0 s
todo.einkaufsliste: 2 open items, plan Plan(delete=(), update=((...),), create=())
todo.einkaufsliste: timed plan TimedPlan(delete=(), update=(), create=(), forget=())
Calendar calendar.home is not available, skipping
```

Ohne Debug-Logging erscheinen nur Warnungen und Fehler. Du findest sie unter
**Einstellungen** > **System** > **Protokolle**.

## Symptome

### Die Integration fehlt in der Liste der Integrationen

Home Assistant wurde nach der Installation nicht neu gestartet, oder der Ordner
liegt am falschen Ort. Die `manifest.json` muss unter
`/config/custom_components/todo_local_calendar_sync/manifest.json` liegen.

### Das Protokoll meldet: Calendar ... is not available

Die Kalender-Entität existiert nicht, oder ihre Integration ist nicht geladen.
Prüfe die Entity-ID im Eintrag. Lösche den Eintrag und füge ihn neu hinzu,
wenn du den Kalender entfernt oder umbenannt hast.

### Das Protokoll meldet: Calendar ... cannot create, update and delete events

Der Kalender unterstützt nicht alle drei. Unterstützt wird nur der Local
Calendar.

### Es erscheint kein Termin

- Ist die Liste wirklich nicht leer? Eine leere Liste erzeugt absichtlich
  keinen Termin.
- Hat sich die Anzahl offener Einträge geändert und blieb für die
  Beruhigungszeit gleich? Der Trigger reagiert nur auf den Zustand der
  Todo-Entität.
- Ist **Bei Listenänderung aktualisieren** eingeschaltet?
- War die Liste oder der Kalender in dem Moment nicht verfügbar? Führe
  `todo_local_calendar_sync.rebuild` aus und lies das Debug-Protokoll.

### Der Termin ändert sich nach dem Umbenennen eines Eintrags nicht

Der Trigger beobachtet die Anzahl offener Einträge. Ein Umbenennen oder ein
neues Fälligkeitsdatum oder eine neue Uhrzeit lässt die Anzahl gleich, daher
startet keine Aktualisierung. Der nächste Nachtlauf oder die nächste Änderung
der Anzahl aktualisiert den Termin. Führe `todo_local_calendar_sync.rebuild`
aus, um es zu erzwingen.

### Alte Termine häufen sich an

- Ist **Termine vergangener Tage löschen** an, entfernt die Integration Termine
  der letzten 60 Tage. Ältere bleiben, lösche sie von Hand.
- Hast du den Titel geändert, passen die alten Termine nicht mehr zum neuen
  Titel. Lösche sie von Hand.
- Wenn du den Verlauf willst, schalte **Termine vergangener Tage löschen** aus.
  Dann ist das erwartet.

### Ein manueller Termin wurde gelöscht

Die Integration löscht nur zwei Arten von Terminen. Erstens ganztägige Termine
mit exakt dem Namen `<Titel> (<Zahl>)`. Nennst du einen manuellen ganztägigen
Termin so, zum Beispiel `Einkaufsliste (1)`, behandelt die Bereinigung ihn als
eigenen. Wähle einen anderen Namen. Zweitens die Termine zur Uhrzeit, die die
Integration selbst angelegt hat. Sie findet sie über ihre gespeicherte
Zuordnung und nie über den Namen.

### Ein Eintrag mit Uhrzeit hat keinen Termin zu dieser Uhrzeit

- Unterstützt die Liste Fälligkeiten? Die eingebaute Einkaufsliste (Shopping
  list) tut das nicht, nutze eine Liste wie Local To-do.
- Hat der Eintrag eine Uhrzeit? Ein Eintrag nur mit Datum erscheint im
  ganztägigen Termin dieses Tages und bekommt keinen Termin zur Uhrzeit.
- Sind **Einträge an ihrem Fälligkeitstag anzeigen** und **Termin für Einträge
  mit Fälligkeitszeit anlegen** eingeschaltet?
- Ist der Eintrag überfällig? Bei eingeschaltetem **Überfällige Einträge auf
  heute mitnehmen** erscheint er nur im ganztägigen Termin von heute.
- Hast du nur die Uhrzeit geändert? Führe `todo_local_calendar_sync.rebuild`
  aus.

### Ein Termin zur Uhrzeit ist zurückgekommen oder meine Änderung ist weg

Die Integration verwaltet diese Termine. Sie legt einen von dir gelöschten neu
an und überschreibt deine Änderung bei der nächsten Aktualisierung. Erledige
den Eintrag oder schalte **Termin für Einträge mit Fälligkeitszeit anlegen**
aus, um das zu beenden. Nutze für alles, was du von Hand ändern willst, einen
separaten Termin im Kalender.

### Ein überfälliger Eintrag fehlt im Termin von heute

**Überfällige Einträge auf heute mitnehmen** ist ausgeschaltet. Der Eintrag
bleibt an seinem Fälligkeitstag, bis du ihn erledigst.

### Die Beschreibung ist leer

**Einträge in der Beschreibung auflisten** ist ausgeschaltet, oder die
Todo-Einträge haben einen leeren Titel.

## Issue melden

Eröffne ein Issue auf GitHub und gib an:

- Deine Home-Assistant-Version und die Installationsart.
- Das Debug-Protokoll der fehlgeschlagenen Aktualisierung (private Daten
  entfernen).
- Die Kalender-Integration, die du nutzt.

## Siehe auch

- [Installation](installation.md)
- [Konfiguration](konfiguration.md)
- [Funktionsweise](funktionsweise.md)
- [English: Troubleshooting](../en/troubleshooting.md)
