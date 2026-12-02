# Troubleshooting

Find the cause of a missing, wrong or duplicated event. Start with debug
logging, then look up the symptom below.

## Turn on debug logging

The integration writes every step to the Home Assistant log at the debug
level. To see it:

1. Go to **Settings** > **Devices & services** and open **To-do Local Calendar
   Sync**.
2. Select the three dots next to the integration and **Enable debug logging**.
3. Reproduce the problem, for example by changing the list.
4. Select **Disable debug logging**. Home Assistant downloads the log file.

You can also enable it in `configuration.yaml`:

```yaml
logger:
  logs:
    custom_components.todo_local_calendar_sync: debug
```

Typical lines:

```text
todo.shopping changed from 1 to 2, rebuilding in 60.0 s
todo.shopping: 2 open items, plan Plan(delete=(), update=((...),), create=())
todo.shopping: timed plan TimedPlan(delete=(), update=(), create=(), forget=())
Calendar calendar.home is not available, skipping
```

Without debug logging only warnings and errors appear. Find them under
**Settings** > **System** > **Logs**.

## Symptoms

### The integration is not in the list of integrations

Home Assistant was not restarted after the installation, or the folder is in
the wrong place. `manifest.json` must be at
`/config/custom_components/todo_local_calendar_sync/manifest.json`.

### The log says: Calendar ... is not available

The calendar entity does not exist or its integration is not loaded. Check the
entity ID in the entry. Delete the entry and add it again if you removed or
renamed the calendar.

### The log says: Calendar ... cannot create, update and delete events

The calendar does not support all three. Only the Local Calendar is
supported.

### No event appears

- Is the list really not empty? An empty list creates no event, by design.
- Did the open count change and stay unchanged for the settle time? The
  trigger fires on the state of the to-do entity only.
- Is **Update when the list changes** switched on?
- Was the list or the calendar unavailable at that moment? Run
  `todo_local_calendar_sync.rebuild` and read the debug log.

### The event does not update after renaming an item

The trigger watches the number of open items. A rename, or a new due date or
time, keeps the number, so no update starts. The next nightly run or the next
count change updates the event. Run `todo_local_calendar_sync.rebuild` to
force it.

### Old events pile up

- If **Delete events of past days** is on, the integration removes events of
  the last 60 days. Older events stay, delete them by hand.
- If you changed the title, the old events no longer match the new title.
  Delete them by hand.
- If you want the history, switch **Delete events of past days** off. This is
  expected then.

### A manual event was deleted

The integration deletes only two kinds of events. The first are all-day events
named exactly `<title> (<number>)`. If you name a manual all-day event like
that, for example `Shopping list (1)`, the cleanup treats it as its own.
Choose a different name. The second are the events at a due time that the
integration created itself, it finds them through its stored link and never by
name.

### An item with a due time has no event at that time

- Does the list support due dates? The built-in Shopping list does not, use a
  list such as Local To-do.
- Does the item have a time? An item with a date only appears in the all-day
  event of that day and gets no event at a time.
- Are **Show items on their due date** and **Create an event for items with a
  due time** switched on?
- Is the item overdue? With **Carry overdue items over to today** on, it
  appears in today's all-day event only.
- Did you only change the time? Run `todo_local_calendar_sync.rebuild`.

### An event at a due time came back or my edit is gone

The integration manages these events. It creates one again that you deleted
and overwrites your edit at the next update. Complete the item or switch
**Create an event for items with a due time** off to stop this. Use a separate
event in the calendar for anything you want to edit by hand.

### An overdue item is not in today's event

**Carry overdue items over to today** is switched off. The item stays on its
due day until you complete it.

### The description is empty

**List the items in the description** is switched off, or the to-do items have
an empty summary.

## Report an issue

Open an issue on GitHub and include:

- Your Home Assistant version and installation type.
- The debug log of the failed update (remove private data).
- The calendar integration you use.

## See Also

- [Installation](installation.md)
- [Configuration](configuration.md)
- [How it works](how-it-works.md)
- [Deutsch: Fehlersuche](../de/fehlersuche.md)
