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
    C --> D[Read the events of the last 60 days up to tomorrow]
    D --> E[Plan: delete, update or create]
    E --> F[Apply the plan through the calendar entity]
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

| Field       | Value                                                     |
|:------------|:----------------------------------------------------------|
| Summary     | `<title> (<number of open items>)`                        |
| Start       | Today, all-day                                            |
| End         | Tomorrow (the end date of all-day events is exclusive)    |
| Description | One `- <item>` line per open item, empty if switched off  |

The date is today in the Home Assistant time zone, so after the nightly run the
event sits on the new day.

## What gets changed

The integration looks at the events from 60 days back until the day after
tomorrow and handles only events whose summary matches `<title> (<number>)`
exactly. Then it plans:

- No open items: delete today's event.
- Open items and no event for today: create it.
- Open items and an event for today: update it in place if the summary or the
  description differs, otherwise leave it alone. Duplicates of today are
  deleted.
- Events of earlier days: delete them. With **Delete events of past days** off
  they stay.
- Events of later days: never touched.

Manual events and events of other lists stay, because the name is matched in
full.

## Direct calendar access

The integration reads the list with the `todo.get_items` action and talks to
the calendar entity directly. It needs no script, no `shell_command` and no
access token. Version 0.1 uses the Local Calendar, which can create, update and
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
