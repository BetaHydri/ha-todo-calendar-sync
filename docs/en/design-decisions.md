# Design decisions

Why the project is built the way it is, which limits that causes, and what
may change later.

## A custom integration instead of a blueprint

Home Assistant can create calendar events but has no action to delete or
change them. A blueprint therefore needs a helper script, a `shell_command` and
an access token, and none of them can be part of a blueprint. The user has to
install and configure all of it by hand.

A custom integration talks to the calendar entity directly. It installs from
the Marketplace, is set up in the user interface and needs no script, no
`shell_command` and no token. It can also update an event in place instead of
replacing it, so calendar apps do not see a new event with a new UID after
every change.

The price is code that has to follow Home Assistant releases. The project
states the tested version and keeps the logic apart from the Home Assistant
glue so the logic is covered by unit tests.

## One entry per list

Each entry connects one to-do list with one calendar and has its own options.
Several lists in one calendar, a dedicated calendar per list and one list in two
calendars all work by adding more entries. There is no list-to-calendar mapping
to fill in, which is easy to get wrong.

## Titles and deletion safety

The event is named `<title> (<number>)`. The title defaults to the name of the
list and is stored at setup. The integration deletes only events whose summary
matches `^<title> \(\d+\)$`. The search window reaches 60 days back and until
two years ahead, or until the latest due day. Manual events and events of other
lists stay.

The setup refuses a title that another list already uses in the same calendar,
because the two lists would delete each other's events.

## Due dates from the native field

The to-do list stores a due date, or a due date and time, for each item. The
integration uses these fields and does not read dates from the item text. Free
text such as `20:30 03.12.2027 Buy bread` needs parsing rules for every
language and format, and a wrong guess silently puts an item on the wrong day.
The native field is checked by Home Assistant, shown by the to-do card and set
by apps and voice assistants.

The calendar shows one all-day event per day, with the time in front of the
item in the description. A timed event for every item would need an identity
per item, which the integration does not store. One event per day keeps the
lifecycle simple: the integration finds its events by name and day.

An overdue open item moves to today's event with its original date, so it stays
visible until it is done. A past event would hide it.

## Direct use of the calendar entity

The calendar component offers update and delete only as entity methods and
WebSocket commands, not as actions. The integration calls the entity methods of
the Local Calendar that the WebSocket commands use as well. These are not a
documented public interface, so a Home Assistant release can change them. That
is why the minimum version is pinned to the tested release.

## Known limits

- The state of a to-do entity is the number of open items. A rename without a
  count change triggers nothing until the next nightly run, the next count
  change or the action `todo_local_calendar_sync.rebuild`.
- The same holds for a change of only the due date of an item.
- Due dates work only with lists that support them. The built-in Shopping list
  does not.
- Only the Local Calendar is supported.
- Removing an entry leaves its events in the calendar.

## Roadmap

- Native to-do triggers (`todo.item_added`, `todo.item_removed`,
  `todo.item_completed`) instead of the state trigger, so renames are seen.
- Other calendars that can create, update and delete events.
- A repair issue when the list or the calendar disappears.

## Related projects

A search on 2026-12-02 found no ready solution that shows to-do items as one
event in a Local Calendar with this lifecycle. These projects solve nearby
problems, the list is not exhaustive:

- `qu4nd/ha-todo-sync` keeps two to-do lists in sync.
- `Matthias2703/ha-calendar-bridge` creates, updates and deletes events for
  Google and CalDAV calendars, not for Local Calendar.
- `daloki83/ha-calendar-sync` synchronizes Google and iCloud calendars.
- `gadgetchnnel/entities_calendar` shows entities as all-day events.

## See Also

- [How it works](how-it-works.md)
- [Configuration](configuration.md)
- [Deutsch: Entwurfsentscheidungen](../de/entwurfsentscheidungen.md)
