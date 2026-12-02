# To-do Local Calendar Sync for Home Assistant

[English](README.md) | [Deutsch](README.de.md)

[![Open this repository in the Home Assistant Marketplace.][market-badge]][market-link]
[![Add the integration to your Home Assistant instance.][add-badge]][add-link]

Show the open items of a Home Assistant to-do list as all-day events in a
Local Calendar, on their due date or today. Add the integration once per list
in the user interface. It needs no scripts, no YAML and no access tokens.

[market-badge]: https://my.home-assistant.io/badges/hacs_repository.svg
[market-link]: https://my.home-assistant.io/redirect/hacs_repository/?owner=BetaHydri&repository=ha-todo-calendar-sync&category=integration
[add-badge]: https://my.home-assistant.io/badges/config_flow_start.svg
[add-link]: https://my.home-assistant.io/redirect/config_flow_start/?domain=todo_local_calendar_sync

## Screenshots

The open items of a to-do list on the left become an all-day event in the
Calendar on the right. The event title shows the number of open items, the
description lists them. The screenshots show the German user interface.

| To-do list                                         | Calendar event                                           |
|:---------------------------------------------------|:---------------------------------------------------------|
| ![The to-do list Einkaufsliste with two open items and six completed items](images/todo-list.png) | ![The event Einkaufen (2) in the calendar with the two open items in its description](images/calendar-event.png) |

Every list is one entry of the integration, each with its own options:

| Entries per list                                   | Options of an entry                                      |
|:---------------------------------------------------|:---------------------------------------------------------|
| ![The integration page with four entries: Battery Issues, Contact Issues, Einkaufen and Zigbee Issues](images/integration-entries.png) | ![The options dialog of the entry Battery Issues](images/options.png) |

## What it does

A to-do list with three open items appears in the calendar like this:

```text
Shopping list (3)        all-day event, today
- Milk
- Bread
- Coffee
```

Complete one item and the event becomes `Shopping list (2)`. Complete the last
one and the event is gone.

Give an item a due date or time and it appears in the event of that day
instead, with the time in front:

```text
Shopping list (1)        all-day event, 3 December 2027
- 20:30 Buy bread
```

The item also gets its own event at that time, 30 minutes long by default:

```text
20:30 - 21:00  Buy bread
```

## Features

- All-day events per list, named `<title> (<number of items>)`, with the items
  in the description.
- Due dates: an item with a due date or time appears in the event of that
  day, with the time in front. Items without one, and overdue items with their
  original date, appear in today's event.
- Events at the due time: an item with a due time also gets its own event at
  that time. For lists of appointments, overdue items can stay on their day
  instead of moving to today.
- Updates shortly after the list changes and every night, so open items move
  to the current day. The event is updated in place.
- Optional history: keep the events of past days instead of deleting them.
- Safe cleanup: only events named exactly `<title> (<number>)` are touched,
  manual events never.
- Several lists: add the integration once per list, with a shared calendar or
  a dedicated calendar for each list.
- Set up and change everything in the user interface. Debug logging is one
  click on the integration page.

## Why a calendar

A to-do list shows what is open. A calendar shows when. Showing the items as
events gives you:

- One view for appointments and tasks, in the calendar card, the calendar page
  and every other place that reads the calendar.
- The count in the title, so you see how much is open without opening the list.
- Due dates in the month and week view, and the items in the description.
- A calendar entity that is `on` while open items exist. Use it as a condition
  or as the state of a dashboard tile.
- Reminders without extra helpers: read the items of the day with
  `calendar.get_events` and put them into a morning notification.
- Optional history of past days.

A dedicated calendar keeps tasks apart from appointments. The
[configuration guide](docs/en/configuration.md) shows a list of problems that
automations fill and the calendar displays.

## Requirements

- Home Assistant 2026.11.0 or newer. Tested on 2026.11.3.
- The Local Calendar integration with a calendar, and a to-do list.

## Installation

Use the first button above to open the repository in the Marketplace
(**Settings** > **Marketplace**) and install **To-do Local Calendar Sync**.
Restart Home Assistant if it asks you to. Then use the second button, or go to
**Settings** > **Devices & services** > **Add integration**, and pick the list
and the calendar.

The [installation guide](docs/en/installation.md) also covers the manual
installation and every step in detail.

## Documentation

| Topic                  | English                                            | Deutsch                                            |
|:-----------------------|:---------------------------------------------------|:---------------------------------------------------|
| Installation           | [installation.md](docs/en/installation.md)         | [installation.md](docs/de/installation.md)         |
| Configuration          | [configuration.md](docs/en/configuration.md)       | [konfiguration.md](docs/de/konfiguration.md)       |
| How it works           | [how-it-works.md](docs/en/how-it-works.md)         | [funktionsweise.md](docs/de/funktionsweise.md)     |
| Troubleshooting        | [troubleshooting.md](docs/en/troubleshooting.md)   | [fehlersuche.md](docs/de/fehlersuche.md)           |
| Design decisions       | [design-decisions.md](docs/en/design-decisions.md) | [entwurfsentscheidungen.md](docs/de/entwurfsentscheidungen.md) |

## Known limits

- The state of a to-do entity is the number of open items. Renaming an item or
  changing its due date or time without changing the count does not trigger an
  update. The next nightly run or the next count change picks it up. The action
  `todo_local_calendar_sync.rebuild` updates all events at once.
- Only the Local Calendar is supported.
- Due dates need a list that supports them, such as Local To-do. The built-in
  Shopping list does not, so all its items appear in today's event.

More in the [design decisions](docs/en/design-decisions.md).

## License

MIT, see [LICENSE](LICENSE).

## See Also

- [Contributing](CONTRIBUTING.md)
- [Changelog](CHANGELOG.md)
- [Local Calendar integration](https://www.home-assistant.io/integrations/local_calendar/)
- [Local To-do integration](https://www.home-assistant.io/integrations/local_todo/)
