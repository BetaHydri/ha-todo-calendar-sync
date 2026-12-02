# How it works

For every list, the integration reads the open items, compares them with the
events in the calendar and changes only what differs. This page explains the
triggers, the rules and the failure handling.

## Overview

```mermaid
flowchart TD
    A[Trigger: list changed, nightly time, start or action] --> B{List and calendar available?}
    B -- no --> Z[Skip, try again at the next trigger]
    B -- yes --> C[todo.get_items: open items]
    C --> D[Read the events from 60 days back to two years ahead]
    D --> E[Plan the all-day events: delete, update or create]
    E --> F[Apply the plan through the calendar entity]
    F --> G[Plan and apply the events at the due times]
```

## Triggers

| Trigger        | Fires                                                           |
|:---------------|:----------------------------------------------------------------|
| List changed   | When the to-do state changed and stayed so for the settle time  |
| Nightly        | Every day at the daily rebuild time (default 00:05)             |
| Start          | When Home Assistant has started and when you add or reload the entry |
| Action         | When you run `todo_local_calendar_sync.rebuild`                 |

The state of a to-do entity is the number of open items. The integration
ignores changes from or to `unavailable` and `unknown`, so a restart or a short
disconnect does not cause an update. A new change during the settle time
restarts the wait, so a burst of changes causes one update.

Updates of one list never overlap. If the list or the calendar is not
available at that moment, the integration skips the update and tries again at
the next trigger.

## The event

There is one event for each day that has open items.

![An all-day event with the number of open items in the title and the items in the description](../../images/calendar-event.png)

| Field       | Value                                                     |
|:------------|:----------------------------------------------------------|
| Summary     | `<title> (<number of items of that day>)`                 |
| Start       | The day of the items, all-day                             |
| End         | The next day (the end date of all-day events is exclusive) |
| Description | One `- <item>` line per item, empty if switched off       |

The days are in the Home Assistant time zone, so after the nightly run the
items without a due date sit in the event of the new day.

## Due dates

With **Show items on their due date** on, the integration reads the due date
or due time that the to-do list stores for each open item. It does not read
dates from the text of the item.

| Item                | Appears in         | Line                                      |
|:--------------------|:-------------------|:------------------------------------------|
| No due date         | Today's event      | `- Milk`                                  |
| Due date, no time   | Event of that day  | `- Milk`                                  |
| Due date and time   | Event of that day  | `- 20:30 Milk`                            |
| Due day has passed  | Today's event      | `- Milk (overdue since 2026-12-01 20:30)` |

In one event the overdue items come first, then the items with a time sorted
by time, then the rest in list order. A time with a time zone is converted to
the Home Assistant time zone. The marker reads `overdue since` in English and
`überfällig seit` in German, other languages use the English text.

The last row applies while **Carry overdue items over to today** is on. With it
off, an item whose day has passed stays in the event of its due day until it is
done.

## Events at the due time

An item with a due time also gets an event at that time, named like the item,
with the length from the options. The calendar returns no id when it creates an
event, so the integration remembers which event belongs to which item in its
own storage file, `.storage/todo_local_calendar_sync.<entry id>`. It finds,
moves and deletes these events through that list only, never by name, so no
other event is touched.

| Item                                          | Event at the due time          |
|:----------------------------------------------|:-------------------------------|
| Due time today or later                       | Created, moved or renamed      |
| Overdue, **Carry overdue items** on           | None, it is in today's all-day event |
| Overdue, **Carry overdue items** off          | Stays on its due day           |
| Completed, deleted, no time, option switched off | Deleted                     |

The event of an earlier day is kept as a history when **Delete events of past
days** is off. An event you deleted by hand is created again at the next
update. Removing the entry removes the storage file, the events stay.

## What gets changed

The integration looks at the events from 60 days back until two years ahead,
or until the latest due day if that is later. With **Carry overdue items over
to today** off it looks back to the oldest due day if that is earlier. It
handles only all-day events whose summary matches `<title> (<number>)` exactly.
Then it plans for every day:

- Items and no event: create the event.
- Items and an event: update it in place if the summary or the description
  differs, otherwise leave it alone. Duplicates of the day are deleted.
- No items and an event: delete it. This also removes the event of a day whose
  items were completed or got another due date.
- Events of earlier days: delete them. With **Delete events of past days** off
  they stay.

Manual events and events of other lists stay, because the name is matched in
full.

## Direct calendar access

The integration reads the list with the `todo.get_items` action and talks to
the calendar entity directly. It needs no script, no `shell_command` and no
access token. It works with the Local Calendar, which can create, update and
delete events. If a calendar cannot do all three, the integration logs a
warning and does nothing.

## Failure handling

The integration logs a warning or an error and does not change the calendar
when something fails: the list or calendar is unavailable, the calendar cannot
create, update and delete events, or Home Assistant reports an error. The next
trigger tries again. Turn on debug logging to see every step (see
[troubleshooting](troubleshooting.md)).

## See Also

- [Installation](installation.md)
- [Configuration](configuration.md)
- [Troubleshooting](troubleshooting.md)
- [Design decisions](design-decisions.md)
- [Deutsch: Funktionsweise](../de/funktionsweise.md)
