# Installation

Installiere die Integration mit dem Marketplace oder von Hand und füge dann
pro Todo-Liste einen Eintrag in der Oberfläche hinzu. Die Anleitung richtet
sich an Home-Assistant-Betreiber.

## Voraussetzungen

- Home Assistant 2026.11.0 oder neuer.
- Die Integration Local Calendar mit mindestens einem Kalender.
- Mindestens eine Todo-Liste (beliebige `todo`-Entität), zum Beispiel aus
  Local To-do.

## Schritt 1: Integration installieren

### Variante A: Marketplace

Seit Home Assistant 2026.11 ist der Marketplace Teil von Home Assistant und
ersetzt HACS.

1. Gehe zu **Einstellungen** > **Marketplace**. Bestätige beim ersten Mal die
   Warnung.
2. Nutze den ersten Button in der [README](../../README.de.md) oder wähle oben
   rechts die Schaltfläche zum Hinzufügen über einen Link (englisch **Add from
   link**), gib `https://github.com/BetaHydri/ha-todo-calendar-sync` ein und
   bestätige. Beim ersten Mal bittet der Marketplace dich, dein GitHub-Konto zu
   verbinden.
3. Öffne **To-do Local Calendar Sync** und installiere es (**Install**).
4. Starte Home Assistant neu, wenn der Marketplace oder eine Reparatur dazu
   auffordert.

### Variante B: manuell

Kopiere den Ordner `custom_components/todo_local_calendar_sync` dieses
Repositorys nach `/config/custom_components/`. Das Ergebnis muss so aussehen:

```text
/config/custom_components/todo_local_calendar_sync/manifest.json
```

Starte danach Home Assistant neu.

## Schritt 2: Liste hinzufügen

1. Gehe zu **Einstellungen** > **Geräte & Dienste** > **Integration
   hinzufügen** und suche nach **To-do Local Calendar Sync**.
2. Wähle die Todo-Liste und den Local Calendar.
3. Gib optional einen Termintitel ein. Leer lassen verwendet den Namen der
   Liste.
4. Wähle **Absenden**.

Die Integration startet sofort. Hat die Liste offene Einträge, erscheint der
Termin gleich im Kalender. Jede Liste ist ein eigener Eintrag auf der
Integrationsseite:

![Die Integrationsseite mit einem Eintrag pro Liste](../../images/integration-entries.png)

## Schritt 3: Ergebnis prüfen

Füge der Liste einen Eintrag hinzu und warte die Beruhigungszeit ab (Standard:
eine Minute). Im Kalender erscheint ein ganztägiger Termin `<Titel> (1)` für
heute, der Eintrag steht in der Beschreibung. Erledige den Eintrag, und der
Termin verschwindet.

![Die Todo-Liste Einkaufsliste mit zwei offenen Einträgen](../../images/todo-list.png)

![Der passende ganztägige Termin Einkaufen (2) im Kalender](../../images/calendar-event.png)

Um alle Termine sofort zu aktualisieren, führe die Aktion
`todo_local_calendar_sync.rebuild` unter **Entwicklerwerkzeuge** > **Aktionen**
aus.

## Weitere Listen hinzufügen

Wiederhole Schritt 2 für jede Liste. Zwei Listen im selben Kalender brauchen
verschiedene Titel. Für einen eigenen Kalender pro Liste lege zuerst pro Liste
einen Local Calendar an (siehe [Konfiguration](konfiguration.md)).

## Bestehende Automation ersetzen

Erzeugt schon eine andere Automation oder ein Skript Termine mit denselben
Namen für dieselbe Liste und denselben Kalender, schalte sie aus, bevor du die
Liste hier hinzufügst. Zwei Lösungen, die dieselben Termine verwalten, löschen
und erzeugen die Arbeit der jeweils anderen neu.

## Aktualisieren und entfernen

- Aktualisieren: Der Marketplace legt eine Update-Entität für die Integration
  an. Installiere das Update unter **Einstellungen** > **Updates** und starte
  Home Assistant neu, wenn eine Reparatur dazu auffordert.
- Liste entfernen: Öffne die Integration, wähle die drei Punkte neben dem
  Eintrag und **Löschen**. Termine, die schon im Kalender stehen, bleiben
  erhalten. Lösche sie im Kalender, wenn du sie nicht mehr willst.
- Deinstallieren: Lösche zuerst alle Einträge. Der Marketplace kann eine
  Integration, die noch eingerichtet ist, nicht deinstallieren, bietet aber
  **Delete and uninstall** an.

## Siehe auch

- [Konfiguration](konfiguration.md)
- [Funktionsweise](funktionsweise.md)
- [Fehlersuche](fehlersuche.md)
- [English: Installation](../en/installation.md)
