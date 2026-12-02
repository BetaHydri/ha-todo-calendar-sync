# Entwurfsentscheidungen

Warum das Projekt so gebaut ist, welche Grenzen sich daraus ergeben und was
sich später ändern kann.

## Eine Custom Integration statt eines Blueprints

Home Assistant kann Kalendertermine anlegen, aber nicht löschen oder ändern.
Ein Blueprint braucht deshalb ein Hilfsskript, einen `shell_command` und ein
Zugriffstoken, und nichts davon kann Teil eines Blueprints sein. Der Anwender
muss alles von Hand installieren und einrichten.

Eine Custom Integration spricht die Kalender-Entität direkt an. Sie wird über
den Marketplace installiert, in der Oberfläche eingerichtet und braucht weder
Skript noch `shell_command` noch Token. Sie kann einen Termin auch an Ort und
Stelle aktualisieren, statt ihn zu ersetzen, daher sehen Kalender-Apps nach
jeder Änderung keinen neuen Termin mit neuer UID.

Der Preis ist Code, der den Home-Assistant-Versionen folgen muss. Das Projekt
nennt die getestete Version und trennt die Logik vom Home-Assistant-Code, damit
die Logik durch Unit-Tests abgedeckt ist.

## Ein Eintrag pro Liste

Jeder Eintrag verbindet eine Todo-Liste mit einem Kalender und hat eigene
Optionen. Mehrere Listen in einem Kalender, ein eigener Kalender pro Liste und
eine Liste in zwei Kalendern gehen alle, indem man weitere Einträge hinzufügt.
Es gibt keine Zuordnung von Liste zu Kalender auszufüllen, die man leicht
falsch ausfüllt.

## Titel und Löschschutz

Der Termin heißt `<Titel> (<Zahl>)`. Der Titel ist standardmäßig der Name der
Liste und wird bei der Einrichtung gespeichert. Die Integration löscht nur
Termine, deren Titel auf `^<Titel> \(\d+\)$` passt. Das Suchfenster reicht 60
Tage zurück und bis zwei Jahre voraus, oder bis zum spätesten Fälligkeitstag.
Manuelle Termine und Termine anderer Listen bleiben.

Die Einrichtung lehnt einen Titel ab, den eine andere Liste im selben Kalender
schon verwendet, weil die beiden Listen sonst die Termine der jeweils anderen
löschen würden.

## Fälligkeit aus dem nativen Feld

Die Todo-Liste speichert für jeden Eintrag ein Fälligkeitsdatum oder ein
Datum mit Uhrzeit. Die Integration nutzt diese Felder und liest keine Daten aus
dem Text des Eintrags. Freier Text wie `20:30 03.12.2027 Brot kaufen` bräuchte
Parse-Regeln für jede Sprache und jedes Format, und ein falscher Treffer legt
einen Eintrag unbemerkt auf den falschen Tag. Das native Feld prüft Home
Assistant, die Todo-Karte zeigt es, und Apps und Sprachassistenten setzen es.

Der Kalender zeigt einen ganztägigen Termin pro Tag, mit der Uhrzeit vor dem
Eintrag in der Beschreibung. Ein Termin mit Uhrzeit pro Eintrag bräuchte eine
Identität pro Eintrag, die die Integration nicht speichert. Ein Termin pro Tag
hält den Lebenszyklus einfach: Die Integration findet ihre Termine an Titel und
Tag.

Ein überfälliger offener Eintrag wandert mit seinem ursprünglichen Datum in
den Termin von heute und bleibt so sichtbar, bis er erledigt ist. Ein Termin
in der Vergangenheit würde ihn verstecken.

## Termine zur Fälligkeitszeit

Ein Eintrag mit Fälligkeitszeit bekommt einen Termin zu dieser Uhrzeit und
zusätzlich seine Zeile im ganztägigen Termin des Tages. Der ganztägige Termin
bleibt die vollständige Übersicht eines Tages, der Termin zur Uhrzeit macht die
Verabredung in der Wochen- und Tagesansicht sichtbar. Die Todo-Liste speichert
keine Länge, daher ist die Länge eine Option, standardmäßig 30 Minuten.

Die Termine heißen wie der Eintrag, der Name kann sie also nicht kennzeichnen,
ohne manuelle Termine mit gleichem Namen zu gefährden. Die Integration speichert
deshalb die Zuordnung von Eintrag zu Termin in einer eigenen Speicherdatei und
berührt nur Termine aus dieser Liste. Der Preis: Eine manuelle Änderung eines
solchen Termins wird überschrieben, und ein von Hand gelöschter Termin kommt
zurück.

Das Mitnehmen überfälliger Einträge auf heute passt zu einer Einkaufsliste,
aber nicht zu einer Liste mit Terminen, bei der der vergangene Termin schon
zeigt, was noch offen ist. Die Option gilt pro Liste, weil jede Liste einen
eigenen Eintrag hat.

## Direkte Nutzung der Kalender-Entität

Die Kalender-Komponente bietet Ändern und Löschen nur als Entitätsmethoden und
WebSocket-Befehle an, nicht als Aktionen. Die Integration ruft die
Entitätsmethoden des Local Calendar auf, die auch die WebSocket-Befehle nutzen.
Das ist keine dokumentierte öffentliche Schnittstelle, ein Home-Assistant-
Release kann sie ändern. Deshalb ist die Mindestversion auf die getestete
Version festgelegt.

## Bekannte Grenzen

- Der Zustand der Todo-Entität ist die Anzahl offener Einträge. Ein Umbenennen
  ohne Änderung der Anzahl löst nichts aus, bis der nächste Nachtlauf, die
  nächste Änderung der Anzahl oder die Aktion
  `todo_local_calendar_sync.rebuild` kommt.
- Dasselbe gilt für eine Änderung nur des Fälligkeitsdatums eines Eintrags.
- Fälligkeiten funktionieren nur mit Listen, die sie unterstützen. Die
  eingebaute Einkaufsliste (Shopping list) tut das nicht.
- Die ganztägigen Termine werden über den Namen und im Suchfenster gefunden.
  Einer, der mehr als zwei Jahre voraus liegt, bleibt zurück, wenn seine
  Einträge weg sind, lösche ihn von Hand. Die Termine zur Uhrzeit sind davon
  nicht betroffen, sie werden über die gespeicherte Zuordnung gefunden.
- Unterstützt wird nur der Local Calendar.
- Beim Entfernen eines Eintrags bleiben seine Termine im Kalender.

## Fahrplan

- Native Todo-Trigger (`todo.item_added`, `todo.item_removed`,
  `todo.item_completed`) statt des State-Triggers, damit auch Umbenennungen
  erkannt werden.
- Weitere Kalender, die Termine anlegen, ändern und löschen können.
- Ein Reparaturhinweis, wenn Liste oder Kalender verschwinden.

## Verwandte Projekte

Eine Suche am 2026-12-02 fand keine fertige Lösung, die Todo-Einträge als
einen Termin in einem Local Calendar mit diesem Lebenszyklus anzeigt. Diese
Projekte lösen Nachbarprobleme, die Liste ist nicht vollständig:

- `qu4nd/ha-todo-sync` hält zwei Todo-Listen synchron.
- `Matthias2703/ha-calendar-bridge` erstellt, ändert und löscht Termine für
  Google- und CalDAV-Kalender, nicht für den Local Calendar.
- `daloki83/ha-calendar-sync` synchronisiert Google- und iCloud-Kalender.
- `gadgetchnnel/entities_calendar` zeigt Entitäten als ganztägige Termine.

## Siehe auch

- [Funktionsweise](funktionsweise.md)
- [Konfiguration](konfiguration.md)
- [English: Design decisions](../en/design-decisions.md)
