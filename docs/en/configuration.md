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

![The options dialog of an entry](../../images/options.png)

| Option                               | Default    | Description                    |
|:-------------------------------------|:-----------|:-------------------------------|
| Event title                          | at setup   | Name of the event              |
| Update when the list changes         | on         | Update after the open count changed |
| Carry open items over to the new day | on         | Update every night             |
| Delete events of past days           | on         | Off keeps the events as a history |
| List the items in the description    | on         | Off leaves the description empty |
| Show items on their due date         | on         | Items appear in the event of their due day |
| Carry overdue items over to today    | on         | Off keeps an overdue item on its due day |
| Create an event for items with a due time | on    | An extra event at that time |
| Duration of these events             | 30 minutes | Length of that event |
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

### Events at the due time

An item with a due time also gets its own event at that time. The event is
named like the item. The to-do list stores a time but no length, so the length
comes from the option **Duration of these events**:

```text
18:00 - 18:30  Buy bread
```

The item still appears in the all-day event of its day. When you change the
time or the name of the item, the event moves or is renamed. When you complete
or delete the item, the event is deleted.

The integration finds these events through its own list of what it created, not
through their name, so it never touches your other events. If you edit such an
event by hand, the next update overwrites your change. If you delete one by
hand, the next update creates it again.

Switch **Create an event for items with a due time** off to get the all-day
event only.

### Lists of appointments

For a list of appointments, switch **Carry overdue items over to today** off.
An overdue item then stays on its due day, in the all-day event and in the event
at its time, until you complete it. The calendar keeps showing what is still
open from the past, so nothing appears twice. When you complete the item, its
events are deleted, or kept as a history if **Delete events of past days** is
off.

Every list has its own entry and its own options, so a shopping list can carry
items over to today while a list of appointments does not.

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

### Reminders and automations

An event at a due time is a normal calendar event, so the calendar trigger of
Home Assistant can start an automation at that time. Add an item with a due
time to the list and the automation runs when the time comes. Completing the
item first deletes the event, so the reminder does not fire.

```yaml
mode: queued
triggers:
  - trigger: calendar
    event: start
    entity_id: calendar.reminders
    # offset: "-00:10:00"  # ten minutes before the time
conditions:
  - condition: template
    value_template: "{{ not trigger.calendar_event.all_day }}"
actions:
  - action: persistent_notification.create
    data:
      message: "{{ trigger.calendar_event.summary }}"
```

Things to know:

- The condition is needed because the list also has its all-day events in the
  same calendar, and they begin at midnight. The condition leaves only the
  events at a due time. A dedicated calendar for the list keeps other
  calendars out of the automation.
- The event is named like the item, so `trigger.calendar_event.summary` is the
  text of the item.
- Home Assistant reads calendars for triggers only every 15 minutes. Plan
  reminders more than 15 minutes ahead, or a trigger may not fire. Use the
  modes `queued` or `parallel` so that events at the same time all run.
- Due times need a list that supports them, such as Local To-do, see
  [Due dates](#due-dates).

### Problem lists from automations

An automation can write a problem into a to-do list and remove it when the
problem is solved. With this integration the open problems also appear in a
calendar, so you see them next to your other plans. Typical lists are offline
door and window contacts, offline Zigbee devices and low batteries.

Set it up like this:

1. Create a Local To-do list, for example `Contact problems`.
2. Create a Local Calendar `Problems`, so the problems have their own color.
3. Add the integration for the list and select that calendar, with the title
   `Contact Issues`.
4. Create an automation that adds an item on a problem and removes it when the
   problem is gone:

```yaml
mode: parallel
triggers:
  - trigger: state
    id: offline
    entity_id:
      - binary_sensor.front_door
      - binary_sensor.kitchen_window
    to: [unavailable, unknown]
  - trigger: state
    id: online
    entity_id:
      - binary_sensor.front_door
      - binary_sensor.kitchen_window
    from: [unavailable, unknown]
    to: ["on", "off"]
actions:
  - variables:
      item_text: >-
        {{ (trigger.to_state.name if trigger.id == 'offline'
        else trigger.from_state.name) }} is offline
  - action: todo.get_items
    target:
      entity_id: todo.contact_problems
    data:
      status: needs_action
    response_variable: existing
  - variables:
      existing_items: >-
        {{ existing['todo.contact_problems']['items']
        | map(attribute='summary') | list }}
  - choose:
      - conditions:
          - condition: trigger
            id: offline
          - condition: template
            value_template: "{{ item_text not in existing_items }}"
        sequence:
          - action: todo.add_item
            target:
              entity_id: todo.contact_problems
            data:
              item: "{{ item_text }}"
      - conditions:
          - condition: trigger
            id: online
          - condition: template
            value_template: "{{ item_text in existing_items }}"
        sequence:
          - action: todo.remove_item
            target:
              entity_id: todo.contact_problems
            data:
              item: "{{ item_text }}"
```

The calendar then shows the all-day event `Contact Issues (2)` with one line
per device. It moves to the new day every night while the problem is open and
disappears when the list is empty.

Things to know:

- The check with `todo.get_items` avoids an error when a device flickers, for
  example when the item is already gone.
- Keep the text of an item stable. If it contains a changing value such as
  `Hallway sensor (12%)`, every new value is a new item and the old one stays.
  Put the value into a notification and keep only the name in the list.
- The integration fires no events of its own. The all-day event begins at
  midnight, so the calendar trigger does not fire when a problem appears. To
  react at once, trigger on the state of the to-do list, which is the number of
  open items, or add the notification to the automation above.
- In a calendar that holds only these lists, the calendar entity is `on` while
  an all-day event exists. You can use it as a single "there are open problems"
  indicator.
- A device that is already offline when you add it to the trigger list creates
  no item, because its state does not change. Add the item by hand once.

### Titles

The title is stored when you add the list. Renaming the to-do list later does
not change it. If you change the title in the options, events with the old
title stay in the calendar and must be deleted by hand.

## See Also

- [Installation](installation.md)
- [How it works](how-it-works.md)
- [Troubleshooting](troubleshooting.md)
- [Deutsch: Konfiguration](../de/konfiguration.md)
