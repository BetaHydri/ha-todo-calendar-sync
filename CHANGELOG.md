# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- Document problem lists from automations as an example setup
- Document the benefits of showing to-do items in a calendar

## [0.3.0] - 2026-12-02

### Added

- Create an event at the due time for items with a due time
- Add the option "Create an event for items with a due time", on by default
- Add the option "Duration of these events", 30 minutes by default
- Add the option "Carry overdue items over to today" for lists of appointments
- Remember which event belongs to which item in a storage file per list

### Changed

- Ignore events with a time when matching the all-day events by name

## [0.2.0] - 2026-12-02

### Added

- Show an item with a due date or time in the event of that day
- Put the time in front of the item in the event description
- Carry overdue items over to today with their original date
- Add the option "Show items on their due date", on by default
- Translate the overdue marker into English and German

### Changed

- Create one all-day event per day with items instead of one for today
- Search the calendar from 60 days back to two years ahead

## [0.1.0] - 2026-12-02

### Added

- Add a custom integration that shows the open items of a list as one event
- Add a setup flow with one entry per list, installable through the Marketplace
- Add an options flow for the title, the update rules, the time and the delay
- Update the event in place instead of replacing it after every change
- Delete only events named exactly `<title> (<number>)`
- Refuse a title that another list already uses in the same calendar
- Keep the events of past days as a history when deletion is switched off
- Add the `todo_local_calendar_sync.rebuild` action to update all events now
- Write every step to the debug log of the integration
- Add English and German translations and documentation
- Add unit tests for the planning logic
- Add the MIT license

[Unreleased]: https://github.com/BetaHydri/ha-todo-calendar-sync/compare/v0.3.0...HEAD
[0.3.0]: https://github.com/BetaHydri/ha-todo-calendar-sync/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/BetaHydri/ha-todo-calendar-sync/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/BetaHydri/ha-todo-calendar-sync/releases/tag/v0.1.0
