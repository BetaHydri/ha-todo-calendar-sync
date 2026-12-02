# Installation

Install the integration with the Marketplace or by hand, then add one entry
per to-do list in the user interface. This guide is for Home Assistant
owners.

## Requirements

- Home Assistant 2026.11.0 or newer.
- The Local Calendar integration with at least one calendar.
- At least one to-do list (any `todo` entity), for example from Local To-do.

## Step 1: Install the integration

### Option A: Marketplace

Since Home Assistant 2026.11 the Marketplace is part of Home Assistant and
replaces HACS.

1. Go to **Settings** > **Marketplace**. The first time, accept the warning.
2. Use the first button in the [README](../../README.md), or select **Add from
   link** in the upper-right corner, enter
   `https://github.com/BetaHydri/ha-todo-calendar-sync` and select **Add**.
   The first time, the Marketplace asks you to connect your GitHub account.
3. Open **To-do Local Calendar Sync** and select **Install**.
4. Restart Home Assistant if the Marketplace or a repair asks you to.

### Option B: manual

Copy the folder `custom_components/todo_local_calendar_sync` of this
repository to `/config/custom_components/`. The result must be:

```text
/config/custom_components/todo_local_calendar_sync/manifest.json
```

Then restart Home Assistant.

## Step 2: Add a list

1. Go to **Settings** > **Devices & services** > **Add integration** and
   search for **To-do Local Calendar Sync**.
2. Choose the to-do list and the Local Calendar.
3. Optionally enter an event title. Leave it empty to use the name of the list.
4. Select **Submit**.

The integration starts at once. If the list has open items, the event appears
in the calendar right away. Every list is one entry on the integration page:

![The integration page with one entry per list](../../images/integration-entries.png)

## Step 3: Check the result

Add an item to the list and wait for the settle time (one minute by default).
The calendar shows an all-day event `<title> (1)` for today, with the item in
its description. Complete the item and the event disappears.

![The to-do list Einkaufsliste with two open items](../../images/todo-list.png)

![The matching all-day event Einkaufen (2) in the calendar](../../images/calendar-event.png)

To update all events immediately, run the action
`todo_local_calendar_sync.rebuild` under **Developer tools** > **Actions**.

## Add more lists

Repeat Step 2 for every list. Two lists in the same calendar need different
titles. For a dedicated calendar per list, add one Local Calendar per list
first (see [configuration](configuration.md)).

## Replace an existing automation

If another automation or script already creates events with the same names for
the same list and calendar, switch it off before you add the list here. Two
solutions that manage the same events delete and recreate each other's work.

## Update and remove

- Update: the Marketplace creates an update entity for the integration. Install
  the update under **Settings** > **Updates** and restart Home Assistant when
  a repair asks you to.
- Remove a list: open the integration, select the three dots next to the
  entry and **Delete**. Events that are already in the calendar stay. Delete
  them in the calendar if you do not want them.
- Uninstall: delete all entries first. The Marketplace cannot uninstall an
  integration that is still set up, but it offers **Delete and uninstall**.

## See Also

- [Configuration](configuration.md)
- [How it works](how-it-works.md)
- [Troubleshooting](troubleshooting.md)
- [Deutsch: Installation](../de/installation.md)
