# Configuration

All settings of the integration and a few typical setups. Everything is set in
the user interface, nothing needs YAML.

## Setup fields

You see these fields when you add a list.

| Field          | Default           | Description                                |
|:---------------|:------------------|:-------------------------------------------|
| To-do list     | none (required)   | The list whose open items appear           |
| Local calendar | none (required)   | The Local Calendar that receives the event |
| Event title    | name of the list  | The event is `<title> (<number>)`          |

The cleanup deletes only events with exactly that name, so manual events are
never touched. Two lists in the same calendar must have different titles. The
setup refuses a title that another list already uses in that calendar.

## Options

Open **Settings** > **Devices & services** > **To-do Local Calendar Sync**,
then select **Configure** at the entry of the list. A change takes effect at
once.

| Option                               | Default    | Description                    |
|:-------------------------------------|:-----------|:-------------------------------|
| Event title                          | at setup   | Name of the event              |
| Update when the list changes         | on         | Update after the open count changed |
| Carry open items over to the new day | on         | Update every night             |
| Delete events of past days           | on         | Off keeps the events as a history |
| List the items in the description    | on         | Off leaves the description empty |
| Show items on their due date         | on         | Items appear in the event of their due day |
| Daily rebuild time                   | `00:05:00` | Used when carrying items over is on |
| Settle time                          | 60 seconds | The count must stay unchanged this long first |

If both update options are off, the event changes only at Home Assistant start
and through the action below.

The settle time prevents an update for every single item when you add several
items in a row.

## Action

`todo_local_calendar_sync.rebuild` updates the events of all lists now. Use it
under **Developer tools** > **Actions** to test a setup, or in your own
automations.

## Due dates

Set a due date, or a due date and time, on an item in the to-do list. The item
then appears in the event of that day, with the time in front:

```text
Shopping list (2)        all-day event, 3 December 2027
- 20:30 Buy bread
- Gift
```

The integration reads the due field of the item. It does not read dates from
the text of the item. The list must support due dates. The Local To-do list
does, the built-in Shopping list does not, so all its items stay in today's
event. Items without a due date stay in today's event as well. An open item
whose due day has passed moves to today's event and shows the original date:

```text
- Buy bread (overdue since 2026-12-01 20:30)
```

Switch **Show items on their due date** off to put every item into today's
event.

A change of only the due date leaves the number of open items the same, so it
triggers no update. The next count change, the nightly run or the action
`todo_local_calendar_sync.rebuild` picks it up.

## Typical setups

### Keep a history

Switch **Delete events of past days** off. Each night the integration creates
a new event for the new day and leaves the older ones in place. You can look
back and see what was open on each day. Only the event of the current day is
replaced.

### Several lists in one calendar

Add the integration once for each list and select the same calendar. Give the
lists different titles, for example `Shopping list` and `Packing list`. The
cleanup of one list never touches the events of the other, because the name is
matched in full. A title that is a prefix of another one, such as `Shopping`
and `Shopping list`, is safe for the same reason.

### A dedicated calendar per list

Add one Local Calendar per list under **Settings** > **Devices & services** >
**Add integration** > **Local Calendar**. Then add each list and select its own
calendar. The cleanup only searches the calendar it is given, so the lists are
fully separate and may even have the same title.

One entry always writes to one calendar. To show a list in two calendars, add
it twice with a different calendar each time.

### Different colors per list

Home Assistant colors events by calendar, not by event, so all lists in one
calendar share one color. For a different color per list, give each list its
own calendar (see above).

### Update only at night

Switch **Update when the list changes** off. The event then changes once per
night. Use this for lists that change often and do not need a live view.

### Update only on changes

Switch **Carry open items over to the new day** off. The event stays on the
day it was last built, so it moves to a new day only when the list changes.

### Titles

The title is stored when you add the list. Renaming the to-do list later does
not change it. If you change the title in the options, events with the old
title stay in the calendar and must be deleted by hand.

## See Also

- [Installation](installation.md)
- [How it works](how-it-works.md)
- [Troubleshooting](troubleshooting.md)
- [Deutsch: Konfiguration](../de/konfiguration.md)
